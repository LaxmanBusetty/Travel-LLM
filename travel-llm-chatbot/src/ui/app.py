import streamlit as st
import requests
import os
import json

# Configuration
BACKEND_URL = os.getenv("BACKEND_URL", "http://backend:8000")
# If running locally without docker-compose networking for testing:
# BACKEND_URL = "http://localhost:8000" 

st.set_page_config(
    page_title="Wanderlust AI",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .stApp {
        /* World Map Background with semi-transparent white overlay for readability */
        background-image: linear-gradient(rgba(255, 255, 255, 0.85), rgba(255, 255, 255, 0.85)), 
                          url("https://upload.wikimedia.org/wikipedia/commons/e/ec/World_map_blank_without_borders.svg");
        background-attachment: fixed;
        background-size: cover;
        background-position: center;
        color: #1a1a1a;
    }
    p, h1, h2, h3, h4, h5, h6, li, span, div {
        color: #1a1a1a;
    }
    .main-header {
        font-family: 'Helvetica Neue', sans-serif;
        color: #2c3e50;
        text-align: center;
        padding: 2rem 0;
        background: linear-gradient(90deg, #4b6cb7 0%, #182848 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3rem;
        font-weight: 700;
    }
    .sub-header {
        text-align: center;
        color: #7f8c8d;
        margin-bottom: 2rem;
    }
    .stButton>button {
        background-color: #e3f2fd !important; /* Light Blue */
        color: #1565c0 !important; /* Dark Blue Text */
        border: 1px solid #1565c0 !important;
        border-radius: 20px;
        padding: 0.5rem 2rem;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        background-color: #bbdefb !important;
        color: #0d47a1 !important;
        transform: scale(1.05);
        border: 1px solid #0d47a1 !important;
    }
    .stButton>button:active {
        background-color: #90caf9 !important;
        color: #0d47a1 !important;
    }
    .chat-message {
        padding: 1.5rem;
        border-radius: 15px;
        margin-bottom: 1rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        background-color: rgba(255, 255, 255, 0.95); /* Ensure text is readable */
        backdrop-filter: blur(5px);
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 5px solid #2196f3;
    }
    .assistant-message {
        background-color: #ffffff;
        border-left: 5px solid #4caf50;
    }
    .sidebar-content {
        background-color: #ffffff;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.05);
    }
    .streamlit-expanderHeader {
        background-color: #e3f2fd !important;
        color: #1565c0 !important;
        border-radius: 10px;
        border: 1px solid #1565c0 !important;
    }
    .streamlit-expanderHeader:hover {
        background-color: #bbdefb !important;
        color: #0d47a1 !important;
    }
    [data-testid="stSidebar"] {
        background-color: #f8f9fa;
    }
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] span, [data-testid="stSidebar"] div, [data-testid="stSidebar"] label {
        color: #333333 !important;
    }
    .stTextArea textarea {
        color: #333333 !important;
        background-color: #ffffff !important;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<h1 class="main-header">🌍 Wanderlust AI</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Your Intelligent Travel Companion. Discover the world with AI.</p>', unsafe_allow_html=True)

# Sidebar for controls
with st.sidebar:
    st.image("https://images.unsplash.com/photo-1488646953014-85cb44e25828?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80", use_column_width=True)
    st.title("⚙️ Control Panel")
    
    with st.expander("1. 🗺️ Data Scraping", expanded=True):
        st.markdown("Enter cities to build your knowledge base.")
        cities_input = st.text_area("Cities (comma separated)", "Paris, Tokyo, New York City, Rome, Bali")
        if st.button("🚀 Scrape Cities"):
            cities = [city.strip() for city in cities_input.split(",") if city.strip()]
            if cities:
                with st.spinner(f"✈️ Flying to {len(cities)} cities to gather info..."):
                    try:
                        response = requests.post(f"{BACKEND_URL}/scrape", json={"cities": cities})
                        if response.status_code == 200:
                            st.success("✅ Mission Complete! Data acquired.")
                            st.json(response.json())
                        else:
                            st.error(f"❌ Mission Failed: {response.text}")
                    except Exception as e:
                        st.error(f"❌ Connection Lost: {e}")
            else:
                st.warning("⚠️ Please enter at least one destination.")

    with st.expander("2. 🧠 Knowledge Indexing", expanded=True):
        st.markdown("Process the data for the AI.")
        if st.button("🏗️ Build Knowledge Base"):
            with st.spinner("🧠 Organizing travel memories..."):
                try:
                    response = requests.post(f"{BACKEND_URL}/build_index")
                    if response.status_code == 200:
                        st.success("✅ Brain Upgrade Complete!")
                        st.json(response.json())
                    else:
                        st.error(f"❌ Error: {response.text}")
                except Exception as e:
                    st.error(f"❌ Connection error: {e}")
    
    st.markdown("---")
    st.markdown("### 💡 Tips")
    st.info("Try asking about:\n- Itineraries\n- Hidden gems\n- Local cuisine\n- Budget tips")

# Main Chat Interface
st.markdown("### 💬 Chat with your Guide")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    role_class = "user-message" if message["role"] == "user" else "assistant-message"
    icon = "👤" if message["role"] == "user" else "🤖"
    
    with st.chat_message(message["role"], avatar=icon):
        st.markdown(message["content"])

# React to user input
if prompt := st.chat_input("Where do you want to go next?"):
    # Display user message in chat message container
    st.chat_message("user", avatar="👤").markdown(prompt)
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Display assistant response in chat message container
    with st.chat_message("assistant", avatar="🤖"):
        message_placeholder = st.empty()
        full_response = ""
        
        try:
            with st.spinner("Thinking..."):
                response = requests.post(f"{BACKEND_URL}/query", json={"query": prompt})
                if response.status_code == 200:
                    data = response.json()
                    answer = data["answer"]
                    sources = data["sources"]
                    
                    full_response = answer
                    
                    # Append sources if available
                    if sources:
                        full_response += "\n\n---\n**📚 Sources:**\n"
                        for source in sources:
                            full_response += f"- [{source.get('city', 'Unknown')}]({source.get('url', '#')})\n"
                            
                    message_placeholder.markdown(full_response)
                else:
                    full_response = f"❌ Error: {response.text}"
                    message_placeholder.error(full_response)
        except Exception as e:
            full_response = f"❌ Connection error: {e}"
            message_placeholder.error(full_response)
            
        # Add assistant response to chat history
        st.session_state.messages.append({"role": "assistant", "content": full_response})
