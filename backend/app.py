    if len(name)<2: return jsonify({'error':'Please enter your full name.'}),400
    if '@' not in email or '.' not in email.split('@')[-1]: return jsonify({'error':'Please enter a valid email address.'}),400
    if len(password)<8: return jsonify({'error':'Password must contain at least 8 characters.'}),400
    conn=db()
    try:
        now=datetime.utcnow().isoformat(timespec='seconds')
        cur=conn.execute('INSERT INTO users(name,email,password_hash,created_at) VALUES(?,?,?,?)',(name,email,generate_password_hash(password),now)); conn.commit(); uid=cur.lastrowid
    except sqlite3.IntegrityError:
        conn.close(); return jsonify({'error':'An account with this email already exists.'}),409
    row=conn.execute('SELECT id,name,email,created_at FROM users WHERE id=?',(uid,)).fetchone(); conn.close()
    session.permanent=True; session['user_id']=uid
    return jsonify({'user':user_safe(row)}),201

@app.post('/api/auth/login')
def login():
    data=request.get_json(silent=True) or {}; email=str(data.get('email','')).strip().lower(); password=str(data.get('password',''))
    conn=db(); row=conn.execute('SELECT * FROM users WHERE email=?',(email,)).fetchone(); conn.close()
    if not row or not check_password_hash(row['password_hash'],password): return jsonify({'error':'Invalid email or password.'}),401
    session.permanent=True; session['user_id']=row['id']
    return jsonify({'user':user_safe(row)})

@app.post('/api/auth/logout')
def logout():
    session.clear(); return jsonify({'message':'Logged out successfully.'})

@app.get('/api/auth/me')
def me():
    user=current_user(); return jsonify({'authenticated':bool(user),'user':user})

@app.get('/api/history')
@login_required
def history():
    conn=db(); rows=conn.execute('SELECT id,company,opportunity,risk_score,risk_level,source,ml_probability,created_at FROM analyses WHERE user_id=? ORDER BY id DESC LIMIT 100',(session['user_id'],)).fetchall(); conn.close()
    return jsonify({'history':[dict(r) for r in rows]})

@app.get('/api/history/<int:analysis_id>')
@login_required
def history_detail(analysis_id):
    conn=db(); row=conn.execute('SELECT * FROM analyses WHERE id=? AND user_id=?',(analysis_id,session['user_id'])).fetchone(); conn.close()
    if not row: return jsonify({'error':'Analysis not found.'}),404
    return jsonify(json.loads(row['result_json']))

@app.get('/api/analytics')
@login_required
def analytics():
    """Private aggregate dashboard based only on the signed-in user's analyses."""
    conn=db(); rows=conn.execute('SELECT risk_score,risk_level,source,ml_probability,result_json,created_at FROM analyses WHERE user_id=? ORDER BY id DESC LIMIT 500',(session['user_id'],)).fetchall(); conn.close()
    total=len(rows)
    risk_counts={'LOW RISK':0,'SUSPICIOUS':0,'HIGH RISK':0,'INSUFFICIENT EVIDENCE':0}
    source_counts={}; category_counts={}; avg_score=0.0; avg_ml=0.0; avg_conf=0.0; recent=[]
    for row in rows:
        d=dict(row); risk_counts[d.get('risk_level') or 'LOW RISK']=risk_counts.get(d.get('risk_level') or 'LOW RISK',0)+1
        src=d.get('source') or 'Other'; source_counts[src]=source_counts.get(src,0)+1
        avg_score += float(d.get('risk_score') or 0); avg_ml += float(d.get('ml_probability') or 0)
        try:
            result=json.loads(d.get('result_json') or '{}')
            avg_conf += float(result.get('evidence_confidence') or 0)
            for f in result.get('rule_analysis',{}).get('factors',[]):
                if f.get('severity') == 'POSITIVE': continue
                cat=f.get('category','Other'); category_counts[cat]=category_counts.get(cat,0)+1
        except Exception: pass
        if len(recent)<8: recent.append({'risk_score':d.get('risk_score'), 'risk_level':d.get('risk_level'), 'source':src, 'created_at':d.get('created_at')})
    return jsonify({'total_analyses':total,'average_risk_score':round(avg_score/total,1) if total else 0,'average_ml_probability':round(avg_ml/total,1) if total else 0,'average_evidence_confidence':round(avg_conf/total,1) if total else 0,'risk_distribution':risk_counts,'source_distribution':source_counts,'risk_factor_distribution':dict(sorted(category_counts.items(), key=lambda x:x[1], reverse=True)),'recent':recent})

@app.delete('/api/history/<int:analysis_id>')
@login_required
def delete_history(analysis_id):
    conn=db(); cur=conn.execute('DELETE FROM analyses WHERE id=? AND user_id=?',(analysis_id,session['user_id'])); conn.commit(); conn.close()
    if cur.rowcount==0: return jsonify({'error':'Analysis not found.'}),404
    return jsonify({'message':'Analysis deleted.'})

@app.patch('/api/profile')
@login_required
def update_profile():
    data=request.get_json(silent=True) or {}; name=str(data.get('name','')).strip()
    if len(name)<2: return jsonify({'error':'Please enter a valid name.'}),400
    conn=db(); conn.execute('UPDATE users SET name=? WHERE id=?',(name,session['user_id'])); conn.commit(); row=conn.execute('SELECT id,name,email,created_at FROM users WHERE id=?',(session['user_id'],)).fetchone(); conn.close()
    return jsonify({'user':user_safe(row)})

@app.post('/api/profile/password')
@login_required
def change_password():
    data=request.get_json(silent=True) or {}; old=str(data.get('old_password','')); new=str(data.get('new_password',''))
    conn=db(); row=conn.execute('SELECT password_hash FROM users WHERE id=?',(session['user_id'],)).fetchone()
    if not row or not check_password_hash(row['password_hash'],old): conn.close(); return jsonify({'error':'Current password is incorrect.'}),400
    if len(new)<8: conn.close(); return jsonify({'error':'New password must contain at least 8 characters.'}),400
    conn.execute('UPDATE users SET password_hash=? WHERE id=?',(generate_password_hash(new),session['user_id'])); conn.commit(); conn.close(); return jsonify({'message':'Password updated successfully.'})

@app.post('/analyze')
@app.post('/api/analyze')
@login_required
def analyze():
    try:
        data=request.get_json(silent=True) or {}
        if len(str(data.get('text',''))) > 30000: return jsonify({'error':'Opportunity text is too long. Please keep it below 30,000 characters.'}),400
        if not data.get('text') and not data.get('url') and not data.get('phone'):
            return jsonify({'error':'Please provide the opportunity text, a URL, or recruiter details.'}),400
        result=analyze_opportunity(data)
        conn=db(); e=result.get('evidence',{}); ml=result.get('ml_analysis',{})
        conn.execute('INSERT INTO analyses(user_id,input_text,source,company,opportunity,risk_score,risk_level,ml_probability,result_json,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)',(session['user_id'],str(data.get('text','')),data.get('source','Other'),e.get('organization',''),e.get('opportunity_name',''),result.get('risk_score',0),result.get('risk_level','LOW RISK'),ml.get('fraud_probability',0),json.dumps(result,ensure_ascii=False),datetime.utcnow().isoformat(timespec='seconds'))); conn.commit(); conn.close()
        return jsonify(result)
    except Exception as e:
        app.logger.error('Analysis error',exc_info=True)
        return jsonify({'error':'An internal error occurred during analysis.','details':str(e)}),500

if __name__=='__main__':
    port=int(os.getenv('PORT',5000)); debug=os.getenv('FLASK_ENV','development').lower()=='development'
    print(f'JobShield AI backend running at http://localhost:{port}')
    print(f'Model directory: {BASE_DIR / "model"}')
    app.run(host='0.0.0.0',port=port,debug=debug)
