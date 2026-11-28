def call_gemini(prompt, files):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={api_key}"
    parts = [{"text": prompt}]
    for f in files:
        parts.append({"inline_data": {"mime_type": f.type, "data": base64.b64encode(f.getvalue()).decode()}})
    r = requests.post(url, json={"contents": [{"parts": parts}]}, timeout=120)
    j = r.json()
    # Agar key galat hai to yahi pe ruk jayega, crash nahi hoga
    if "candidates" not in j:
        st.error(f"Google ka error: {j}")
        st.warning("Key galat hai ya nayi key banao. Purani wali leak ho gayi thi.")
        st.stop()
    text = j["candidates"][0]["content"]["parts"][0]["text"].replace("```json","").replace("```","").strip()
    return json.loads(text)
