import uuid
from pathlib import Path
import requests
import streamlit as st

st.set_page_config(page_title='Gym Fitness AI', page_icon='🏋️', layout='wide')
st.markdown('''<style>.stApp{background:#f5f7f9;color:#18252b} [data-testid="stHeader"]{background:transparent} h1,h2,h3{color:#183b36} .stButton button{background:#176b56;color:white;border-radius:12px}</style>''', unsafe_allow_html=True)
if 'session_id' not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
    st.session_state.messages = []
    st.session_state.page = 'Home'

def navigate(page):
    st.session_state.page = page

def send(message):
    url = st.secrets.get('N8N_CHAT_URL', '')
    if not url.startswith('https://'):
        raise ValueError('Configure your HTTPS n8n Chat URL in Streamlit secrets first.')
    response = requests.post(url, json={'action':'sendMessage','sessionId':st.session_state.session_id,'chatInput':message}, timeout=60)
    response.raise_for_status()
    data = response.json()
    if isinstance(data,list) and data:
        data = data[0]
    if isinstance(data,dict):
        data = data.get('output') or data.get('text') or data.get('message')
    if not isinstance(data,str) or not data.strip():
        raise ValueError('Unexpected n8n response. Check the Chat Trigger response configuration.')
    return data

st.sidebar.title('GYM FITNESS AI')
for page in ['Home','AI Fitness Assistant','BMI Assessment','Appointment','About & Contact']:
    st.sidebar.button(page,on_click=navigate,args=(page,),use_container_width=True)
page = st.session_state.page
if page == 'Home':
    st.image(str(Path(__file__).parent/'images'/'gym_hero.png'),use_container_width=True)
    st.title('YOUR FITNESS JOURNEY STARTS HERE')
    st.write('Discover your fitness level with our AI-powered personal fitness assistant.')
    st.button('START FITNESS ASSESSMENT',on_click=navigate,args=('AI Fitness Assistant',),type='primary')
    a,b,c=st.columns(3)
    a.subheader('01 · Connect'); a.write('Chat with our fitness assistant.')
    b.subheader('02 · Assess'); b.write('Understand your BMI screening result.')
    c.subheader('03 · Consult'); c.write('Request personal guidance.')
elif page == 'AI Fitness Assistant':
    st.title('AI Fitness Assistant')
    st.caption('Your messages are sent to the configured n8n service. Share only information needed for your assessment. BMI is not a diagnosis.')
    if st.button('Start a new conversation'):
        st.session_state.session_id=str(uuid.uuid4()); st.session_state.messages=[]; st.rerun()
    if not st.session_state.messages:
        with st.chat_message('assistant'):
            st.write('Welcome! Type Hello to begin your fitness assessment.')
    for role,message in st.session_state.messages:
        with st.chat_message(role): st.write(message)
    if prompt:=st.chat_input('Type your message'):
        st.session_state.messages.append(('user',prompt))
        with st.chat_message('user'): st.write(prompt)
        with st.chat_message('assistant'):
            try:
                with st.spinner('Connecting to your fitness assistant...'): answer=send(prompt)
                st.write(answer); st.session_state.messages.append(('assistant',answer))
            except Exception:
                st.error('Unable to connect to the agent. Check your secrets, published workflow and n8n execution logs, then try again.')
elif page == 'BMI Assessment':
    st.title('BMI Assessment')
    with st.form('bmi'):
        name=st.text_input('Name'); age=st.number_input('Age',min_value=1,max_value=120,value=25)
        gender=st.selectbox('Gender',['Prefer not to say','Female','Male','Other'])
        weight=st.number_input('Weight (kg)',min_value=1.0,max_value=500.0,value=65.0)
        height=st.number_input('Height (cm)',min_value=30.0,max_value=250.0,value=165.0)
        submitted=st.form_submit_button('Calculate BMI')
    if submitted:
        if age<20: st.info('Age-specific growth charts and professional guidance are needed for people under 20.')
        else:
            bmi=weight/(height/100)**2
            category='Underweight' if bmi<18.5 else 'Healthy weight' if bmi<25 else 'Overweight' if bmi<30 else 'Obesity range'
            st.subheader(f'{name or "Your"} — Fitness assessment'); st.metric('BMI',f'{bmi:.1f}'); st.write(category)
        st.caption('BMI is a screening tool, not a medical diagnosis.')
        st.button('Request a consultation',on_click=navigate,args=('Appointment',))
elif page == 'Appointment':
    st.title('Request a personal fitness consultation')
    st.write('Our personal fitness assistant can discuss your fitness goals. Requests are not confirmed bookings.')
    with st.form('appointment'):
        name=st.text_input('Name'); contact=st.text_input('Contact email or phone'); date=st.date_input('Preferred date'); time=st.time_input('Preferred time')
        consent=st.checkbox('I agree to send these details to the fitness assistant via n8n.')
        submitted=st.form_submit_button('Send request to agent')
    if submitted:
        if not name.strip() or not contact.strip() or not consent: st.warning('Enter your name, contact details and consent.')
        else:
            try:
                with st.spinner('Sending request...'): answer=send(f'Appointment request: name {name}, contact {contact}, preferred date {date}, time {time}. Do not claim booking or staff notification unless verified.')
                st.write(answer); st.info('Request sent to the AI agent. Staff receipt and booking are not verified.')
            except Exception: st.error('Request could not be sent. Check the n8n configuration.')
else:
    st.title('About & Contact')
    st.write('Gym Fitness AI helps visitors understand their BMI screening results and request personal fitness guidance.')
    st.write('Use the appointment page to contact the fitness assistant. Gym contact details can be added by the website owner.')
