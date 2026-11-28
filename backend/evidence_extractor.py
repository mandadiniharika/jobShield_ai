"""JobShield AI evidence extraction.
Context-aware extraction for fees, compensation and sensitive-information requests.
"""
import re
from urllib.parse import urlparse

URL_RE = re.compile(r'https?://[^\s<>"\',;]+[^\s<>"\',;.\]}>]')
EMAIL_RE = re.compile(r'(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b')
PHONE_RE = re.compile(r'(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{9}(?!\d)|\+?[1-9]\d{1,2}[\s.-]?\d{3,4}[\s.-]?\d{4}')

PLATFORM_DOMAINS = {
    "chat.whatsapp.com": ("WhatsApp", "communication"), "whatsapp.com": ("WhatsApp", "communication"), "web.whatsapp.com": ("WhatsApp", "communication"),
    "t.me": ("Telegram", "communication"), "telegram.me": ("Telegram", "communication"), "discord.gg": ("Discord", "communication"), "discord.com": ("Discord", "communication"), "slack.com": ("Slack", "communication"),
    "forms.easebuzz.in": ("Easebuzz", "registration"), "easebuzz.in": ("Easebuzz", "payment"), "forms.google.com": ("Google Forms", "registration"), "docs.google.com": ("Google Docs/Forms", "registration"), "google.com": ("Google", "platform"),
    "typeform.com": ("Typeform", "registration"), "surveymonkey.com": ("SurveyMonkey", "registration"), "razorpay.com": ("Razorpay", "payment"), "pages.razorpay.com": ("Razorpay", "payment"), "instamojo.com": ("Instamojo", "payment"), "cashfree.com": ("Cashfree", "payment"), "paytm.com": ("Paytm", "payment"),
    "unstop.com": ("Unstop", "registration"), "dare2compete.com": ("Unstop (formerly D2C)", "registration"), "eventbrite.com": ("Eventbrite", "registration"), "linktr.ee": ("Linktree", "aggregator"), "bio.link": ("Bio.link", "aggregator"),
    "linkedin.com": ("LinkedIn", "portal"), "www.linkedin.com": ("LinkedIn", "portal"), "youtube.com": ("YouTube", "media"), "youtu.be": ("YouTube", "media"), "instagram.com": ("Instagram", "social"), "facebook.com": ("Facebook", "social"), "twitter.com": ("X / Twitter", "social"), "x.com": ("X / Twitter", "social"), "medium.com": ("Medium", "blog"),
    "bit.ly": ("Bitly Shortener", "shortener"), "tinyurl.com": ("TinyURL Shortener", "shortener"), "cutt.ly": ("Cuttly Shortener", "shortener"), "rb.gy": ("RB.gy Shortener", "shortener"), "shorturl.at": ("ShortURL", "shortener"), "t.co": ("Twitter Shortener", "shortener"), "ow.ly": ("Owly Shortener", "shortener"), "is.gd": ("is.gd", "shortener")
}
FREE_EMAIL_DOMAINS = {"gmail.com", "yahoo.com", "yahoo.co.in", "outlook.com", "hotmail.com", "rediffmail.com", "icloud.com", "proton.me", "protonmail.com", "zoho.com"}

FEE_KEYWORD_PATTERNS = [
    (r'(?i)\binternship\s+fee\b', "Internship Fee"), (r'(?i)\bregistration\s+fee\b', "Registration Fee"), (r'(?i)\btraining\s+fee\b', "Training Fee"),
    (r'(?i)\bsecurity\s+deposit\b', "Security Deposit"), (r'(?i)\bprocessing\s+fee\b', "Processing Fee"), (r'(?i)\bcertificate\s+fee\b', "Certificate Fee"),
    (r'(?i)\boffer[- ]?letter\s+fee\b', "Offer-Letter Fee"), (r'(?i)\bapplication\s+fee\b', "Application Fee"), (r'(?i)\bexamination\s+fee\b', "Examination Fee"),
    (r'(?i)\benrollment\s+fee\b', "Enrollment Fee"), (r'(?i)\bseat\s+reservation\s+fee\b', "Seat Reservation Fee"), (r'(?i)\brefundable\s+deposit\b', "Refundable Deposit"),
    (r'(?i)\bcourse\s+fee\b', "Course Fee")
]

SENSITIVE_PATTERNS = [
    (r'(?i)\baadhaar(?:\s+card|\s+number)?\b', "Aadhaar Card / Number"),
    (r'(?i)\bpan(?:\s+card|\s+number)?\b', "PAN Card / Number"),
    (r'(?i)\b(?:bank\s+account(?:\s+number)?|ifsc(?:\s+code)?|passbook)\b', "Bank Account / Passbook"),
    (r'(?i)\botp\b|\bone\s+time\s+password\b', "OTP (One-Time Password)"),
    (r'(?i)\b(?:upi\s+pin|atm\s+pin)\b', "UPI / ATM PIN"), (r'(?i)\bcvv\b', "Card CVV"), (r'(?i)\bpassword\b', "Account Password"),
    (r'(?i)\b(?:credit\s+card|debit\s+card)(?:\s+number)?\b', "Card Details")
]
URGENCY_PATTERNS = [
    (r'(?i)\blimited\s+(?:number\s+of\s+)?seats\b', "Limited Seats"), (r'(?i)\burgent(?:\s+requirement)?\b', "Urgent"), (r'(?i)\bapply\s+immediately\b', "Apply Immediately"),
    (r'(?i)\bimmediate\s+joining\b', "Immediate Joining"), (r'(?i)\bfirst\s+come\s+first\s+served\b', "First Come First Served"), (r'(?i)\blast\s+(?:date|chance|day)\b', "Deadline Pressure / Last Chance"),
    (r'(?i)\btoday\s+only\b', "Today Only"), (r'(?i)\bhurry(?:\s+up)?\b', "Hurry Up")
]
GUARANTEE_PATTERNS = [r'(?i)\bguaranteed\s+job\b', r'(?i)\b100%\s+(?:job\s+)?placement\b', r'(?i)\bguaranteed\s+placement\b', r'(?i)\bassured\s+placement\b', r'(?i)\bdirect\s+selection\s+without\s+interview\b', r'(?i)\bno\s+interview\s+required\b', r'(?i)\b100%\s+selection\b']

NEGATION_RE = re.compile(r'(?i)\b(?:no|not|without|zero|free|never|doesn[\'’]?t|do[\'’]?s?\s+not)\b')
REQUEST_RE = re.compile(r'(?i)\b(?:send|share|submit|provide|upload|enter|give|enter|verify|forward|tell|message)\b')
PAYMENT_RE = re.compile(r'(?i)\b(?:pay|deposit|transfer|charge|cost|fee|payment|registration)\b')


def clean_text(text: str) -> str:
    return re.sub(r'\s+', ' ', (text or '')).strip()


def extract_domain(url: str) -> str:
    try:
        netloc = urlparse(url).netloc.lower().split(':')[0]
        return netloc[4:] if netloc.startswith('www.') else netloc
    except Exception:
        return ''


def extract_urls(text: str, supplied_url: str = '') -> list:
    found = URL_RE.findall(text or '')
    clean_urls = [re.sub(r'[\),.;\]\}>]+$', '', u) for u in found]
    if supplied_url and supplied_url.strip(): clean_urls.append(supplied_url.strip())
    return list(dict.fromkeys([u for u in clean_urls if u]))


def extract_emails(text: str, supplied_email: str = '') -> list:
    found = EMAIL_RE.findall(text or '')
    if supplied_email and supplied_email.strip(): found.append(supplied_email.strip())
    return list(dict.fromkeys(e.lower() for e in found))


def extract_phone_numbers(text: str, supplied_phone: str = '') -> list:
    found = PHONE_RE.findall(text or '')
    if supplied_phone and supplied_phone.strip(): found.append(supplied_phone.strip())
    return list(dict.fromkeys(p.strip() for p in found if len(re.sub(r'[^\d+]', '', p)) >= 10))


def _is_negated(text: str, start: int, window: int = 45) -> bool:
    prefix = text[max(0, start-window):start]
    return bool(NEGATION_RE.search(prefix))


def _has_request_context(text: str, start: int, end: int) -> bool:
    window = text[max(0, start-45):min(len(text), end+45)]
    return bool(REQUEST_RE.search(window))


def extract_fee_details(text: str) -> dict:
    t = text or ''
    detected_fees, fee_types = [], set()
    total_fee_amount = None
    fee_amount_regex = re.compile(r'(?i)(internship\s+fee|registration\s+fee|training\s+fee|processing\s+fee|certificate\s+fee|offer[- ]?letter\s+fee|security\s+deposit|application\s+fee|course\s+fee|seat\s+reservation\s+fee|refundable\s+deposit|fee)\s*[:\-]?\s*(?:rs\.?|inr|₹)?\s*([0-9]+(?:,[0-9]+)*(?:\.[0-9]+)?)(?:\s*/-)?', re.I)
    for m in fee_amount_regex.finditer(t):
        if _is_negated(t, m.start()): continue
        raw_type, raw_amt = m.group(1).strip(), m.group(2).replace(',', '')
        label = next((label for pattern, label in FEE_KEYWORD_PATTERNS if re.search(pattern, raw_type)), 'Fee Required')
        amount = f'₹{raw_amt}'
        detected_fees.append({'type': label, 'amount': amount, 'raw_match': m.group(0).strip()}); fee_types.add(label); total_fee_amount = total_fee_amount or amount

    for pattern, label in FEE_KEYWORD_PATTERNS:
        for m in re.finditer(pattern, t):
            if label in fee_types or _is_negated(t, m.start()): continue
            nearby = t[m.end():m.end()+55]
            amount_m = re.search(r'(?i)(?:rs\.?|inr|₹)\s*([0-9]+(?:,[0-9]+)?)', nearby)
            amount = f'₹{amount_m.group(1).replace(",", "")}' if amount_m else 'Amount specified in message'
            detected_fees.append({'type': label, 'amount': amount, 'raw_match': m.group(0)}); fee_types.add(label)
            if total_fee_amount is None and amount.startswith('₹'): total_fee_amount = amount

    pay_re = re.compile(r'(?i)\b(?:pay|deposit|transfer|charge|cost)\s*(?:of)?\s*(?:rs\.?|inr|₹)\s*([0-9]+(?:,[0-9]+)?)')
    for m in pay_re.finditer(t):
        if _is_negated(t, m.start()): continue
        amount = f'₹{m.group(1).replace(",", "")}'
        if not any(f['amount'] == amount for f in detected_fees):
            detected_fees.append({'type':'Required Payment','amount':amount,'raw_match':m.group(0).strip()}); fee_types.add('Required Payment'); total_fee_amount = total_fee_amount or amount

    return {'fee_required': bool(detected_fees), 'fee_amount': total_fee_amount or ('None' if not detected_fees else 'Not specified'), 'fee_type': ', '.join(sorted(fee_types)) if fee_types else 'None', 'fee_details': detected_fees}


def extract_compensation(text: str, fee_details: list) -> list:
    t = text or ''
    fee_amounts = {re.sub(r'[^\d]', '', f.get('amount','')) for f in fee_details if re.sub(r'[^\d]', '', f.get('amount',''))}
    patterns = [r'(?i)\b(?:stipend|salary|remuneration|ctc|package|pay)\s*[:\-]\s*(?:rs\.?|inr|₹)?\s*([0-9]+(?:,[0-9]+)*(?:\.[0-9]+)?(?:\s?(?:k|lpa|per month|pm|monthly|pa))?)', r'(?i)(?:rs\.?|inr|₹)\s*([0-9]+(?:,[0-9]+)*)\s*(?:per\s+month|/month|pm|stipend|salary)\b', r'(?i)\b([0-9]+(?:\.[0-9]+)?(?:\s*-\s*[0-9]+(?:\.[0-9]+)?)?\s*lpa)\b', r'(?i)\b([0-9]+\s*k\s*(?:/|\s*per\s*)month)\b']
    found = []
    for pattern in patterns:
        for m in re.finditer(pattern, t):
            raw_val = m.group(1).strip(); num_val = re.sub(r'[^\d]', '', raw_val)
            if num_val in fee_amounts: continue
            prefix = t[max(0,m.start()-35):m.start()].lower()
            if any(x in prefix for x in ['fee','deposit','charge','cost','pay to register']): continue
            found.append(m.group(0).strip())
    return list(dict.fromkeys(found))


def extract_entities_and_separation(text: str, urls: list, source: str = '', supplied_company: str = '') -> dict:
    t, clean_t = text or '', clean_text(text)
    organization = clean_text(supplied_company) if supplied_company else ''
    platform = content_provider = support_provider = registration_platform = communication_platform = ''
    for u in urls:
        dom = extract_domain(u)
        if dom in PLATFORM_DOMAINS:
            name, typ = PLATFORM_DOMAINS[dom]
            if typ in {'communication','social'}: communication_platform = name
            elif typ in {'registration','payment','portal','aggregator'}: registration_platform = name
            else: platform = name
            if typ == 'portal': platform = name
        elif 'easebuzz' in dom: registration_platform = 'Easebuzz'
        elif 'whatsapp' in dom: communication_platform = 'WhatsApp'
    if re.search(r'(?i)whatsapp\s+group', t): communication_platform = 'WhatsApp'
    if not platform:
        m = re.search(r'(?i)\b(?:on|register on|portal)\s+(campus\s+commune)\b', clean_t)
        if m: platform = 'Campus Commune'
        elif re.search(r'(?i)\bunstop\b', clean_t): platform = 'Unstop'
        elif re.search(r'(?i)\bhackerearth\b', clean_t): platform = 'HackerEarth'
    m = re.search(r'(?i)content\s+provided\s+by\s+([A-Za-z0-9&.,()\' -]+?)(?:\.|\n|$|, Maryland|, USA|, India)', t)
    if m: content_provider = clean_text(m.group(1)).strip(' ,.-')
    else:
        m = re.search(r'(?i)offered\s+by\s+([A-Za-z0-9&.,()\' -]+?)(?:\s+as|\.|\n|$)', t)
        if m: content_provider = clean_text(m.group(1)).strip(' ,.-')
    m = re.search(r'(?i)([A-Za-z0-9&.,()\' -]+?)\s+will\s+provide(?:\s+end-to-end)?\s+support', t)
    if m: support_provider = clean_text(m.group(1)).strip(' ,.-')
    if re.search(r'(?i)\bcodevita\b', t): opportunity_name, opp_type = 'CodeVita', 'Competition / Contest'
    elif re.search(r'(?i)\bgpu\s+programming\b', t): opportunity_name, opp_type = 'GPU Programming Virtual Internship', 'Internship'
    else:
        opp_type = 'Other'
        if re.search(r'(?i)\b(?:hackathon|contest|competition|coding\s+contest)\b', t): opp_type = 'Competition / Contest'
        elif re.search(r'(?i)\binternship|intern\b', t): opp_type = 'Internship'
        elif re.search(r'(?i)\bjob|hiring|recruitment|full-time|developer|engineer|analyst\b', t): opp_type = 'Job'
        elif re.search(r'(?i)\bworkshop|training|bootcamp|course\b', t): opp_type = 'Course / Training'
        m = re.search(r'(?i)(?:internship\s+on|opportunity\s+(?:to\s+do|for)\s+(?:a\s+)?|register\s+for|role\s*[:\-]\s*|position\s*[:\-]\s*)([A-Za-z0-9&+/ -]{3,60})', t)
        opportunity_name = clean_text(m.group(1)).strip(' ,.-') if m else (f'{opp_type} Opportunity' if opp_type != 'Other' else 'Opportunity Posting')
    if not organization:
        m = re.search(r'(?i)\b([A-Z0-9&]{2,30})\s+is\s+pleased\s+to\s+introduce\b', t); organization = m.group(1).strip() if m else organization
        if not organization:
            m = re.search(r'(?i)\b(?:steps\s+from|from|at)\s+([A-Z0-9&]{2,30})\b', t)
            if m and m.group(1).upper() not in {'HOME','CAMPUS','SCRATCH','COLLEGE','TODAY','NOW','US','YOU'}: organization = m.group(1).strip()
        if not organization:
            m = re.search(r'(?i)\b(?:company|organization|employer|institution|college)\s*[:\-]\s*([A-Za-z0-9&.,()\' -]{2,60})', t)
            if m: organization = clean_text(m.group(1)).split('\n')[0].strip(' ,.-')
        for name, pat in [('GVPCEW',r'\bGVPCEW\b'),('TCS',r'\bTCS\b'),('Infosys',r'\bInfosys\b'),('Tata Consultancy Services',r'\bTata\s+Consultancy\s+Services\b')]:
            if not organization and re.search(pat,t,re.I): organization=name
    bad = {'easebuzz','forms.easebuzz.in','whatsapp','chat.whatsapp.com','google','forms.google.com','unstop','bitly'}
    if organization and (organization.lower() in bad or any(x in organization.lower() for x in PLATFORM_DOMAINS)): organization=''
    if not organization:
        for u in urls:
            dom=extract_domain(u)
            if dom and dom not in PLATFORM_DOMAINS and not any(p in dom for p in ['easebuzz','whatsapp','google','bit.ly','t.me']): organization=dom.split('.')[-2].upper(); break
    return {'organization':organization or 'Not specified in text','platform':platform or 'Direct / None specified','content_provider':content_provider or 'Not specified','support_provider':support_provider or 'Not specified','registration_platform':registration_platform or 'Direct / Website','communication_platform':communication_platform or 'Direct','opportunity_name':opportunity_name,'opportunity_type':opp_type}


def extract_evidence(text: str, source: str = '', url: str = '', email: str = '', phone: str = '', recruiter: str = '', company: str = '') -> dict:
    raw_text=text or ''; urls=extract_urls(raw_text,url); emails=extract_emails(raw_text,email); phones=extract_phone_numbers(raw_text,phone)
    entities=extract_entities_and_separation(raw_text,urls,source,company)
    fees=extract_fee_details(raw_text); compensation=extract_compensation(raw_text,fees['fee_details'])
    urgency_matches=[label for pattern,label in URGENCY_PATTERNS if re.search(pattern,raw_text)]
    guaranteed_job=any(re.search(p,raw_text) for p in GUARANTEE_PATTERNS)
    sensitive_requests=[]
    for pattern,label in SENSITIVE_PATTERNS:
        for m in re.finditer(pattern,raw_text):
            if _is_negated(raw_text,m.start()): continue
            if _has_request_context(raw_text,m.start(),m.end()) or re.search(r'(?i)\b(?:details|documents|information|proof)\b', raw_text[max(0,m.start()-35):m.end()+35]): sensitive_requests.append(label); break
    startup_claim=bool(re.search(r'(?i)\b(?:dpiit|startup\s+india|recognized\s+startup|recognised\s+startup)\b',raw_text))
    recruiter_name=clean_text(recruiter)
    if not recruiter_name:
        m=re.search(r'(?i)\b(?:contact|hr|recruiter|coordinator)\s*[:\-]\s*([A-Za-z0-9 .]{3,40})',raw_text)
        if m: recruiter_name=clean_text(m.group(1))
    is_phone_call=source.lower()=='phone call'
    phone_call_notice='Phone number alone does not establish recruiter identity. Additional evidence is required.' if (is_phone_call or (phones and not emails and not urls)) else None
    url_domains=list(dict.fromkeys(extract_domain(u) for u in urls if extract_domain(u))); email_domains=list(dict.fromkeys(e.split('@')[-1].lower() for e in emails if '@' in e))
    return {**entities,'urls':urls,'url_domains':url_domains,'emails':emails,'email_domains':email_domains,'phone_numbers':phones,'recruiter_name':recruiter_name or 'Not provided','source':source or 'Not provided','compensation':compensation or ['None mentioned in posting'],'fee_required':fees['fee_required'],'fee_amount':fees['fee_amount'],'fee_type':fees['fee_type'],'fee_details':fees['fee_details'],'guaranteed_job':guaranteed_job,'urgency_detected':bool(urgency_matches),'urgency_indicators':urgency_matches,'sensitive_information_requests':list(dict.fromkeys(sensitive_requests)),'startup_claim':startup_claim,'phone_call_notice':phone_call_notice}
