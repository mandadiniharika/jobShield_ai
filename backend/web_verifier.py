"""
JobShield AI - Public Web Verifier Module
Verifies:
1. Organization existence & official website
2. Specific opportunity existence (e.g. TCS CodeVita, GVPCEW GPU Programming)
3. URL reachability & domain correlation
4. Recruiter email domain consistency
5. Startup / DPIIT recognition claims

Returns verifiable statuses:
VERIFIED, NOT VERIFIED, NOT FOUND, MISMATCH, UNABLE TO VERIFY, NOT PROVIDED, NOT APPLICABLE.
Never fabricates evidence or confuses 'not verified' with 'fake'.
"""

import re
import socket
from urllib.parse import urlparse, quote_plus
import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5"
}

FREE_MAIL_DOMAINS = {
    "gmail.com", "yahoo.com", "yahoo.co.in", "outlook.com", "hotmail.com",
    "rediffmail.com", "icloud.com", "proton.me", "protonmail.com", "zoho.com", "yopmail.com"
}

REQUEST_TIMEOUT = 5


def search_web(query: str, max_results: int = 5) -> list:
    """
    Performs web search via DuckDuckGo HTML without API keys.
    Gracefully catches any network or timeout issues.
    """
    if not query or len(query.strip()) < 2:
        search_web.last_status = "invalid"
        return []

    search_url = f"https://html.duckduckgo.com/html/?q={quote_plus(query.strip())}"
    try:
        resp = requests.get(search_url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        if resp.status_code != 200:
            search_web.last_status = "unavailable"
            return []

        soup = BeautifulSoup(resp.text, "html.parser")
        results = []
        for r in soup.select(".result"):
            a = r.select_one(".result__a")
            if not a:
                continue
            title = a.get_text(" ", strip=True)
            link = a.get("href", "")

            # Unpack duckduckgo redirect link if present
            if "uddg=" in link:
                m = re.search(r'uddg=([^&]+)', link)
                if m:
                    import urllib.parse
                    link = urllib.parse.unquote(m.group(1))

            snippet_el = r.select_one(".result__snippet")
            snippet = snippet_el.get_text(" ", strip=True) if snippet_el else ""

            if link and title:
                results.append({
                    "title": title,
                    "url": link,
                    "snippet": snippet
                })
            if len(results) >= max_results:
                break
        search_web.last_status = "ok"
        return results
    except Exception as e:
        # Network down, DNS fail, timeout, or search service failure
        search_web.last_status = "unavailable"
        return []


search_web.last_status = "unknown"


def check_url_reachability(url: str) -> dict:
    """
    Attempts to connect to the supplied URL to check if it is active.
    """
    if not url or not url.strip():
        return {
            "status": "NOT PROVIDED",
            "reachable": False,
            "status_code": None,
            "final_url": "",
            "details": "No opportunity URL was submitted."
        }

    target = url.strip()
    if not target.startswith("http://") and not target.startswith("https://"):
        target = "https://" + target

    try:
        # Use HEAD first for speed, fallback to GET if method not allowed
        try:
            resp = requests.head(target, headers=HEADERS, timeout=REQUEST_TIMEOUT, allow_redirects=True)
        except Exception:
            resp = requests.get(target, headers=HEADERS, timeout=REQUEST_TIMEOUT, allow_redirects=True)

        if resp.status_code < 400:
            return {
                "status": "VERIFIED",
                "reachable": True,
                "status_code": resp.status_code,
                "final_url": resp.url,
                "details": f"URL is active and reachable (HTTP {resp.status_code})."
            }
        elif resp.status_code == 404:
            return {
                "status": "NOT FOUND",
                "reachable": False,
                "status_code": 404,
                "final_url": resp.url,
                "details": "Submitted URL returned 404 Not Found."
            }
        else:
            return {
                "status": "NOT VERIFIED",
                "reachable": True,
                "status_code": resp.status_code,
                "final_url": resp.url,
                "details": f"Server responded with HTTP status {resp.status_code}."
            }
    except requests.exceptions.Timeout:
        return {
            "status": "UNABLE TO VERIFY",
            "reachable": False,
            "status_code": None,
            "final_url": target,
            "details": "Connection timed out while attempting to reach URL."
        }
    except requests.exceptions.RequestException as e:
        return {
            "status": "UNABLE TO VERIFY",
            "reachable": False,
            "status_code": None,
            "final_url": target,
            "details": f"The URL could not be reached because the verification request failed: {str(e)[:140]}"
        }
    except Exception as e:
        return {
            "status": "UNABLE TO VERIFY",
            "reachable": False,
            "status_code": None,
            "final_url": target,
            "details": f"The URL verification service could not complete the check: {str(e)[:140]}"
        }


def _meaningful_tokens(value: str) -> set:
    stop = {"the", "and", "for", "of", "company", "limited", "ltd", "private", "pvt", "services", "service", "official", "website"}
    return {x for x in re.findall(r"[a-z0-9]+", (value or "").lower()) if len(x) > 2 and x not in stop}


def verify_organization(org_name: str, submitted_urls: list = None) -> dict:
    """Identify a likely official organization domain using stricter name/domain evidence."""
    clean_org = (org_name or '').strip()
    if not clean_org or clean_org.lower() in {'not specified in text', 'not specified', 'unknown', 'none'}:
        return {'status':'NOT PROVIDED','official_website':None,'public_evidence':[],'details':'Organization name was not clearly identified in the opportunity.'}
    results = search_web(f'"{clean_org}" official website', max_results=5) or search_web(clean_org, max_results=5)
    if not results:
        if getattr(search_web,'last_status','unknown') == 'unavailable':
            return {'status':'UNABLE TO VERIFY','official_website':None,'public_evidence':[],'details':'Public web verification was unavailable. This does not establish that the organization is fake.'}
        return {'status':'NOT FOUND','official_website':None,'public_evidence':[],'details':f"No clear public organization record was found for '{clean_org}'. This does not establish that the organization is fake."}
    org_tokens=_meaningful_tokens(clean_org); evidence=[]; candidates=[]
    blocked={'wikipedia.org','linkedin.com','facebook.com','youtube.com','instagram.com','x.com','twitter.com'}
    for r in results:
        domain=urlparse(r['url']).netloc.lower().replace('www.','')
        title_tokens=_meaningful_tokens(r['title']); domain_tokens=_meaningful_tokens(domain.rsplit('.',1)[0])
        title_overlap=len(org_tokens & title_tokens)/(max(1,len(org_tokens)))
        domain_overlap=len(org_tokens & domain_tokens)/(max(1,len(org_tokens)))
        exact_acronym=clean_org.lower().replace(' ','') in domain.replace('.','')
        score=max(title_overlap*0.55+domain_overlap*0.45, 1.0 if exact_acronym else 0.0)
        evidence.append({'title':r['title'],'domain':domain,'snippet':r['snippet'][:180],'match_score':round(score,2)})
        if domain and domain not in blocked and score >= 0.65: candidates.append((score,domain,r))
    if candidates:
        candidates.sort(key=lambda x:x[0],reverse=True); score,domain,_=candidates[0]
        return {'status':'VERIFIED','official_website':f'https://{domain}','public_evidence':evidence,'details':f"Strong public evidence matched '{clean_org}' to the likely domain '{domain}' (identity match score {score:.2f})."}
    return {'status':'NOT VERIFIED','official_website':None,'public_evidence':evidence,'details':f"Search results were found, but they did not provide a strong enough organization-name/domain match for '{clean_org}'."}

def verify_specific_opportunity(org_name: str, opp_name: str, opp_type: str = '') -> dict:
    """Require strong evidence for the organization AND the specific opportunity title."""
    clean_org=(org_name or '').strip(); clean_opp=(opp_name or '').strip()
    if not clean_opp or clean_opp.lower() in {'opportunity posting','job opportunity','not specified'}:
        return {'status':'NOT APPLICABLE','evidence_found':False,'matches':[],'details':'A specific opportunity title was not identifiable.'}
    query=f'"{clean_org}" "{clean_opp}"' if clean_org and clean_org.lower() not in {'not specified in text','unknown'} else f'"{clean_opp}"'
    results=search_web(query,max_results=5) or search_web(f'{clean_org} {clean_opp}',max_results=5)
    if not results:
        if getattr(search_web,'last_status','unknown')=='unavailable': return {'status':'UNABLE TO VERIFY','evidence_found':False,'matches':[],'details':'Public search was unavailable; the specific opportunity could not be independently confirmed.'}
        return {'status':'NOT FOUND','evidence_found':False,'matches':[],'details':f"No public records matching '{clean_opp}' were found."}
    org_tokens=_meaningful_tokens(clean_org); opp_tokens=_meaningful_tokens(clean_opp); matches=[]
    for r in results:
        corpus=(r['title']+' '+r['snippet']).lower(); title_tokens=_meaningful_tokens(r['title']); corpus_tokens=_meaningful_tokens(corpus)
        opp_overlap=len(opp_tokens & corpus_tokens)/max(1,len(opp_tokens)); org_overlap=len(org_tokens & corpus_tokens)/max(1,len(org_tokens)) if org_tokens else 1
        title_opp_overlap=len(opp_tokens & title_tokens)/max(1,len(opp_tokens))
        strong=(opp_overlap>=0.75 and (org_overlap>=0.5 or not org_tokens)) or (title_opp_overlap>=0.75 and org_overlap>=0.5)
        if strong:
            matches.append({'title':r['title'],'url':r['url'],'snippet':r['snippet'][:180],'opportunity_match':round(opp_overlap,2),'organization_match':round(org_overlap,2)})
    if matches:
        return {'status':'VERIFIED','evidence_found':True,'matches':matches,'details':f"Strong public evidence was found for the specific opportunity '{clean_opp}', including organization/title corroboration."}
    return {'status':'NOT VERIFIED','evidence_found':False,'matches':[],'details':f"Public results were found, but they did not strongly corroborate both the organization and the specific opportunity '{clean_opp}'."}

def verify_email_domain(emails: list, org_name: str, verified_website: str = '') -> dict:
    """Free mail is a caution signal; custom domains are verified only when they match a verified site."""
    if not emails: return {'status':'NOT PROVIDED','email':None,'domain':None,'is_free_mail':False,'details':'No recruiter/contact email was provided.'}
    primary=emails[0].lower().strip(); domain=primary.split('@')[-1] if '@' in primary else ''; is_free=domain in FREE_MAIL_DOMAINS
    if is_free:
        return {'status':'MISMATCH' if org_name and org_name.lower() not in {'not specified in text','unknown'} else 'NOT VERIFIED','email':primary,'domain':domain,'is_free_mail':True,'details':f"Contact uses free webmail (@{domain}); corporate affiliation cannot be established from the email address alone."}
    if verified_website:
        official=urlparse(verified_website).netloc.lower().replace('www.','')
        if domain==official or domain.endswith('.'+official): return {'status':'VERIFIED','email':primary,'domain':domain,'is_free_mail':False,'details':f"Email domain @{domain} matches the verified organization domain."}
        return {'status':'MISMATCH','email':primary,'domain':domain,'is_free_mail':False,'details':f"Custom email domain @{domain} does not match the verified organization domain ({official})."}
    return {'status':'NOT VERIFIED','email':primary,'domain':domain,'is_free_mail':False,'details':f"Custom email domain @{domain} was detected, but the organization domain could not be independently verified."}

def verify_startup_dpiit(org_name: str, startup_claimed: bool) -> dict:
    """
    Verifies claims of DPIIT recognition under Startup India.
    If no evidence is found, returns NOT VERIFIED with explanatory note.
    Does NOT declare startup fake.
    """
    if not startup_claimed:
        return {
            "status": "NOT APPLICABLE",
            "details": "No DPIIT or Startup India recognition was claimed."
        }

    clean_org = (org_name or "").strip()
    if not clean_org or clean_org.lower() in {"not specified in text", "unknown"}:
        return {
            "status": "NOT VERIFIED",
            "details": "DPIIT recognition was claimed, but no specific company name was provided to check against Startup India directory."
        }

    query = f'"{clean_org}" DPIIT recognized startup india'
    results = search_web(query, max_results=3)

    verified = False
    evidence_snippet = ""
    for r in results:
        text = (r["title"] + " " + r["snippet"]).lower()
        if "dpiit" in text or "startup india" in text:
            verified = True
            evidence_snippet = r["snippet"][:150]
            break

    if verified:
        return {
            "status": "VERIFIED",
            "details": f"Found public references supporting DPIIT recognition for '{clean_org}'."
        }
    elif not results and getattr(search_web, "last_status", "unknown") == "unavailable":
        return {
            "status": "UNABLE TO VERIFY",
            "details": "Public search was unavailable, so DPIIT recognition could not be checked."
        }
    else:
        return {
            "status": "NOT FOUND",
            "details": f"DPIIT recognition for '{clean_org}' could not be independently confirmed through public registries. Note: 'Not verified' does not mean the startup is fake."
        }


def run_web_verification(evidence: dict) -> dict:
    """
    Aggregates all public web verification checks into a structured result.
    """
    org_name = evidence.get("organization", "")
    opp_name = evidence.get("opportunity_name", "")
    opp_type = evidence.get("opportunity_type", "")
    urls = evidence.get("urls", [])
    emails = evidence.get("emails", [])
    startup_claim = evidence.get("startup_claim", False)

    # 1. Organization Check
    org_res = verify_organization(org_name, urls)

    # 2. Specific Opportunity Check
    opp_res = verify_specific_opportunity(org_name, opp_name, opp_type)

    # 3. URL Reachability Check
    primary_url = urls[0] if urls else ""
    url_res = check_url_reachability(primary_url)

    # 4. Email Domain Check
    email_res = verify_email_domain(emails, org_name, org_res.get("official_website", ""))

    # 5. Domain identity is separate from simple HTTP reachability.
    submitted_domain = urlparse(primary_url).netloc.lower().replace("www.", "") if primary_url else ""
    official_domain = urlparse(org_res.get("official_website") or "").netloc.lower().replace("www.", "")
    if not submitted_domain:
        url_identity_status = "NOT PROVIDED"
        url_identity_details = "No opportunity URL was submitted."
    elif not official_domain:
        url_identity_status = "NOT VERIFIED"
        url_identity_details = "The URL is reachable/checked separately, but no verified organization domain is available for identity comparison."
    elif submitted_domain == official_domain or submitted_domain.endswith("." + official_domain):
        url_identity_status = "MATCH"
        url_identity_details = f"Submitted domain {submitted_domain} matches the verified organization domain {official_domain}."
    else:
        url_identity_status = "MISMATCH"
        url_identity_details = f"Submitted domain {submitted_domain} does not match the verified organization domain {official_domain}."

    # 6. Startup / DPIIT Check
    dpiit_res = verify_startup_dpiit(org_name, startup_claim)

    return {
        "organization_verification": org_res["status"],
        "official_website": org_res.get("official_website"),
        "organization_details": org_res.get("details"),
        "public_evidence": org_res.get("public_evidence", []),

        "opportunity_verification": opp_res["status"],
        "opportunity_details": opp_res.get("details"),
        "opportunity_evidence": opp_res.get("matches", []),

        "url_verification": url_res["status"],
        "url_reachable": url_res.get("reachable", False),
        "url_details": url_res.get("details"),
        "url_identity_verification": url_identity_status,
        "url_identity_details": url_identity_details,

        "email_verification": email_res["status"],
        "email_details": email_res.get("details"),

        "dpiit_verification": dpiit_res["status"],
        "dpiit_details": dpiit_res.get("details")
    }
