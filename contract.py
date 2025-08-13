import streamlit as st
import requests
from io import BytesIO
import base64
import pdfplumber 

st.set_page_config(page_title='Construction Contract Risk Assessment and Renegotiation', page_icon='👁️')

st.markdown('# Construction Contract Risk Assessment and Renegotiation')
api_key = st.text_input('Perplexity API Key', '', type='password')

# Get user inputs
text_input = st.text_input('Project state or country', '')
img_input = st.file_uploader('Images', accept_multiple_files=True)

# Send API request
if st.button('Send'):
    if not api_key:
        st.warning('API Key required')
        st.stop()
    if not (text_input or img_input):
        st.warning('You can\'t just send nothing!')
        st.stop()
    msg_content = []
    if text_input:
        msg_content.append(
            f"""
            Considering the law in ${text_input} and general best practice for managing construction contract risk find the highest risk clauses and create a table summarising these risks.
            In the table you must include the columns as risk type, risk description, risk severity (1-10), article number, page number. Write this table back to me.*
            Below the table write a renegotiation letter outlining my concerns with the terms and with suggestions over fairer terms which we'd like to discuss further. Ignore any terms which would be non negotiable like compliance with local laws.*
            """
        )
    for img in img_input:
        file_type = img.name.split('.')[-1].lower()
        if file_type in ['png', 'jpg', 'jpeg', 'gif', 'webp', 'pdf']:
            if file_type == 'pdf':
                text = ''
                with pdfplumber.open(BytesIO(img.read())) as pdf:
                    for page in pdf.pages:
                        text = page.extract_text()
                        if text:
                            msg_content.append(text)
            else:
                encoded_img = base64.b64encode(img.read()).decode('utf-8')
                msg_content.append(f'data:image/jpeg;base64,{encoded_img}')
        else:
            st.warning('Only .jpg, .png, .gif, .webp, or .pdf are supported')
            st.stop()
    
    # Example Perplexity API call (replace with actual endpoint and payload)
    url = "https://api.perplexity.ai/v1/complete"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "pplx-70b-online",  # or your preferred model
        "messages": [{"role": "user", "content": "\n".join(msg_content)}],
        "max_tokens": 2000,
        "temperature": 0.0
    }
    response = requests.post(url, headers=headers, json=payload)
    if response.status_code == 200:
        result = response.json()
        st.write(result.get("choices", [{}])[0].get("message", {}).get("content", "No response"))
    else:
        st.error(f"API Error: {response.status_code} {response.text}")