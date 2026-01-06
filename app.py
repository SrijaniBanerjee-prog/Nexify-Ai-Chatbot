import streamlit as st

from google import genai
from google.genai import types

from datetime import datetime


st.title("Nexify Ai Chatbot")   #title portion 

with st.sidebar:                  #side prompt box
    st.header("Configuration")

    api_key = st.text_input(
        "Enter your api key",
        type = "password"
    )

    model_name = st.selectbox(
        "Select Model:",
        ["gemini-2.5-flash","gemini-2.5-pro"]
    )

if "messages" not in st.session_state:              #store chat history
    st.session_state.messages = []

for message in st.session_state.messages:                 #this used to store messages chat not to mix with current chat response
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        st.caption(f"*{message["timestamp"]}*")

if prompt := st.chat_input("What would you like to know?"):         #user prompt box
    if not api_key:
        st.error("Please enter API Key")
        st.stop()

    timestamp = datetime.now().strftime("%Y-%m-%D %H:%M:%S")      #storing as a dictionary later converting to seperate category of list and store the details under that specific category
    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt,
            "timestamp": timestamp
        }
    )

    with st.chat_message("user"):     #to show user  his own details of his prompt
        st.markdown(prompt)
        st.caption(f"*{timestamp}*")

    with st.chat_message("assistant"):
        try:
            contents = []
            for msg in st.session_state.messages:               #chat history for LLMs
                role = "model"if msg["role"] == "assistant" else "user"
                contents.append(
                    {
                        "role": role,
                        "parts": [{"text": msg["content"]}]
                    }
                )

            client = genai.Client(api_key=api_key)  #now for actually chatting with llm we need the client

            response_stream = client.models.generate_content_stream(           #its all about stream to get the fast reply instead of waiting for whole compile process(check about stream word)
                model = model_name, 
                contents = contents
                # config=types.GenerateContentConfig(
                #     system_instructions = " Talk in Meterorologist lingo."
                # )
            )

            response_placeholder = st.empty()
            full_response = ""

            for chunk in response_stream:
                if hasattr(chunk, "text") and chunk.text:
                    full_response += chunk.text
                    response_placeholder.markdown(full_response + "|")

            response_placeholder.markdown(full_response)
            response_timestamp = datetime.now().strftime("%Y-%m-%D %H:%M:%S")
            st.caption(f"*{response_timestamp}*")

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": full_response,
                    "timestamp": response_timestamp
                }
            )
        
        except Exception as e:
            st.error(f"Error: {str(e)}")