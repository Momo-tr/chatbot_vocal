import streamlit as st
import speech_recognition as sr
import re
import math
import os
from collections import Counter


#  CONFIGURATION DE LA PAGE

st.set_page_config(
    page_title="Chatbot Vocal IA",
    page_icon="🎙️",
    layout="centered",
    initial_sidebar_state="collapsed"
)


# STYLES CSS PERSONNALISÉS

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@400;600;800&display=swap');

/* Variables globales */
:root {
    --bg: #0a0a0f;
    --surface: #13131f;
    --border: #1e1e35;
    --accent: #7c3aed;
    --accent-glow: rgba(124, 58, 237, 0.3);
    --cyan: #06b6d4;
    --text: #e2e8f0;
    --muted: #64748b;
    --user-bg: #1a1240;
    --bot-bg: #0f1a2e;
}

html, body, [class*="css"] {
    font-family: 'Syne', sans-serif;
    background-color: var(--bg);
    color: var(--text);
}

/* Fond principal animé */
.stApp {
    background: linear-gradient(135deg, #0a0a0f 0%, #0d0d1a 50%, #0a0f0a 100%);
    min-height: 100vh;
}

/* Titre */
h1 {
    font-family: 'Syne', sans-serif !important;
    font-weight: 800 !important;
    background: linear-gradient(90deg, #7c3aed, #06b6d4, #7c3aed);
    background-size: 200%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    animation: shimmer 3s linear infinite;
    text-align: center;
    letter-spacing: -1px;
}

@keyframes shimmer {
    0% { background-position: 0% 50%; }
    100% { background-position: 200% 50%; }
}

/* Sous-titre */
.subtitle {
    text-align: center;
    color: var(--muted);
    font-family: 'Space Mono', monospace;
    font-size: 0.75rem;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 2rem;
}

/* Conteneur chat */
.chat-container {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1.5rem;
    min-height: 300px;
    max-height: 450px;
    overflow-y: auto;
    margin-bottom: 1.5rem;
    box-shadow: 0 0 40px rgba(124, 58, 237, 0.05);
}

/* Message utilisateur */
.msg-user {
    display: flex;
    justify-content: flex-end;
    margin-bottom: 1rem;
}

.msg-user .bubble {
    background: linear-gradient(135deg, #4c1d95, #1e1b4b);
    border: 1px solid #5b21b6;
    border-radius: 16px 16px 4px 16px;
    padding: 0.75rem 1rem;
    max-width: 75%;
    font-size: 0.9rem;
    color: #e2e8f0;
    box-shadow: 0 4px 12px rgba(124, 58, 237, 0.2);
}

/* Message bot */
.msg-bot {
    display: flex;
    justify-content: flex-start;
    margin-bottom: 1rem;
    gap: 0.5rem;
    align-items: flex-start;
}

.bot-icon {
    width: 32px;
    height: 32px;
    background: linear-gradient(135deg, #164e63, #0e7490);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1rem;
    flex-shrink: 0;
    border: 1px solid #0891b2;
}

.msg-bot .bubble {
    background: linear-gradient(135deg, #0f172a, #0f1a2e);
    border: 1px solid #1e3a5f;
    border-radius: 16px 16px 16px 4px;
    padding: 0.75rem 1rem;
    max-width: 75%;
    font-size: 0.9rem;
    color: #cbd5e1;
    box-shadow: 0 4px 12px rgba(6, 182, 212, 0.1);
}

/* Badge de type d'entrée */
.input-badge {
    font-family: 'Space Mono', monospace;
    font-size: 0.6rem;
    padding: 2px 8px;
    border-radius: 999px;
    display: inline-block;
    margin-bottom: 4px;
}

.badge-text {
    background: rgba(124, 58, 237, 0.15);
    border: 1px solid #5b21b6;
    color: #a78bfa;
}

.badge-voice {
    background: rgba(6, 182, 212, 0.15);
    border: 1px solid #0891b2;
    color: #67e8f9;
}

/* Zone de saisie */
.stTextInput input {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    color: var(--text) !important;
    font-family: 'Syne', sans-serif !important;
    padding: 0.75rem 1rem !important;
    transition: border-color 0.3s;
}

.stTextInput input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px var(--accent-glow) !important;
}

/* Boutons */
.stButton > button {
    background: linear-gradient(135deg, #5b21b6, #7c3aed) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 600 !important;
    padding: 0.6rem 1.5rem !important;
    transition: all 0.3s !important;
    box-shadow: 0 4px 15px rgba(124, 58, 237, 0.3) !important;
}

.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(124, 58, 237, 0.5) !important;
}

/* Bouton micro - style différent */
.mic-btn > button {
    background: linear-gradient(135deg, #0c4a6e, #0369a1) !important;
    box-shadow: 0 4px 15px rgba(6, 182, 212, 0.3) !important;
}

.mic-btn > button:hover {
    box-shadow: 0 8px 25px rgba(6, 182, 212, 0.5) !important;
}

/* Statut d'enregistrement */
.recording-status {
    text-align: center;
    font-family: 'Space Mono', monospace;
    font-size: 0.75rem;
    color: var(--cyan);
    padding: 0.5rem;
    border-radius: 8px;
    background: rgba(6, 182, 212, 0.05);
    border: 1px solid rgba(6, 182, 212, 0.2);
    animation: pulse 1.5s ease-in-out infinite;
}

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
}

/* Message de bienvenue */
.welcome-msg {
    text-align: center;
    color: var(--muted);
    font-family: 'Space Mono', monospace;
    font-size: 0.8rem;
    padding: 2rem;
}

/* Info box */
.info-box {
    background: rgba(6, 182, 212, 0.05);
    border: 1px solid rgba(6, 182, 212, 0.2);
    border-radius: 12px;
    padding: 1rem;
    font-size: 0.8rem;
    color: var(--muted);
    font-family: 'Space Mono', monospace;
    margin-top: 1rem;
}

.info-box strong {
    color: var(--cyan);
}

/* Separateur */
.separator {
    text-align: center;
    color: var(--muted);
    font-size: 0.75rem;
    font-family: 'Space Mono', monospace;
    margin: 0.5rem 0;
}

/* Scrollbar */
.chat-container::-webkit-scrollbar {
    width: 4px;
}
.chat-container::-webkit-scrollbar-track {
    background: transparent;
}
.chat-container::-webkit-scrollbar-thumb {
    background: var(--border);
    border-radius: 2px;
}

/* Transcript box */
.transcript-box {
    background: rgba(6, 182, 212, 0.08);
    border: 1px solid rgba(6, 182, 212, 0.25);
    border-radius: 10px;
    padding: 0.75rem 1rem;
    font-family: 'Space Mono', monospace;
    font-size: 0.8rem;
    color: var(--cyan);
    margin-bottom: 0.5rem;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border) !important;
}

/* Selectbox */
.stSelectbox select {
    background: var(--surface) !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
}

/* Metric */
.stMetric {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    padding: 1rem !important;
}
</style>
""", unsafe_allow_html=True)



# CHARGEMENT ET PRÉTRAITEMENT DU CORPUS


@st.cache_data
def load_corpus(filepath: str):
    """Charge et tokenise le corpus en phrases."""
    if not os.path.exists(filepath):
        return []
    with open(filepath, "r", encoding="utf-8") as f:
        raw = f.read()
    sentences = [s.strip() for s in raw.split("\n") if s.strip()]
    return sentences


def simple_tokenize(text: str) -> list[str]:
    """Tokenisation simple basée sur les mots."""
    stopwords_fr = {
        "le", "la", "les", "de", "du", "des", "un", "une", "et", "en",
        "est", "qui", "que", "pour", "par", "sur", "dans", "avec", "au",
        "aux", "ou", "il", "elle", "ils", "elles", "nous", "vous", "ce",
        "se", "sa", "son", "ses", "leur", "leurs", "une", "à", "l", "d"
    }
    tokens = re.findall(r"\b[a-zA-ZÀ-ÿ]{2,}\b", text.lower())
    return [t for t in tokens if t not in stopwords_fr]


def build_tfidf_vectors(sentences: list[str]) -> list[dict]:
    """Construit des vecteurs TF-IDF simples pour chaque phrase."""
    # TF
    tf_vectors = [Counter(simple_tokenize(s)) for s in sentences]

    # IDF
    n = len(sentences)
    all_terms = set(t for tf in tf_vectors for t in tf)
    idf = {}
    for term in all_terms:
        df = sum(1 for tf in tf_vectors if term in tf)
        idf[term] = math.log((n + 1) / (df + 1)) + 1

    # TF-IDF
    tfidf_vectors = []
    for tf in tf_vectors:
        vec = {}
        total = sum(tf.values()) or 1
        for term, count in tf.items():
            vec[term] = (count / total) * idf.get(term, 1)
        tfidf_vectors.append(vec)

    return tfidf_vectors


def cosine_similarity(v1: dict, v2: dict) -> float:
    """Calcule la similarité cosinus entre deux vecteurs."""
    all_keys = set(v1) | set(v2)
    dot = sum(v1.get(k, 0) * v2.get(k, 0) for k in all_keys)
    mag1 = math.sqrt(sum(x ** 2 for x in v1.values()))
    mag2 = math.sqrt(sum(x ** 2 for x in v2.values()))
    if mag1 == 0 or mag2 == 0:
        return 0.0
    return dot / (mag1 * mag2)


 
# FONCTION CHATBOT PRINCIPALE


def chatbot_response(user_input: str, sentences: list[str], tfidf_vectors: list[dict]) -> str:
    """
    Génère une réponse du chatbot basée sur la similarité TF-IDF.
    Fonctionne avec texte ou transcription vocale.
    """
    if not user_input or not sentences:
        return "Je n'ai pas de corpus chargé pour répondre."

    greetings = {"bonjour", "salut", "hello", "bonsoir", "coucou", "hey"}
    user_lower = user_input.lower().strip()

    if any(g in user_lower for g in greetings):
        return "Bonjour ! Je suis votre assistant IA. Posez-moi une question sur l'intelligence artificielle, le machine learning ou d'autres sujets technologiques."

    farewells = {"au revoir", "bye", "adieu", "à bientôt", "merci"}
    if any(f in user_lower for f in farewells):
        return "Au revoir ! N'hésitez pas à revenir si vous avez d'autres questions."

    # Vectoriser la question utilisateur
    user_tokens = Counter(simple_tokenize(user_input))
    total = sum(user_tokens.values()) or 1
    user_vec = {t: c / total for t, c in user_tokens.items()}

    best_score = 0.0
    best_response = None

    for sent, vec in zip(sentences, tfidf_vectors):
        score = cosine_similarity(user_vec, vec)
        if score > best_score:
            best_score = score
            best_response = sent

    threshold = 0.05
    if best_score < threshold or best_response is None:
        return (
            "Je n'ai pas trouvé d'information pertinente dans ma base de connaissances. "
            "Essayez de me poser une question sur l'IA, le machine learning, Python ou la reconnaissance vocale."
        )

    return best_response



# RECONNAISSANCE VOCALE


def transcribe_speech(language: str = "fr-FR") -> tuple[str | None, str | None]:
    """
    Transcrit la parole de l'utilisateur en texte.
    Retourne (texte, erreur).
    """
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 300
    recognizer.dynamic_energy_threshold = True

    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=1)
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=15)

        # Essai avec Google Speech Recognition
        text = recognizer.recognize_google(audio, language=language)
        return text, None

    except sr.WaitTimeoutError:
        return None, "⏱️ Délai dépassé. Veuillez parler après avoir cliqué sur le bouton."
    except sr.UnknownValueError:
        return None, "🔇 Parole non comprise. Parlez plus clairement près du microphone."
    except sr.RequestError as e:
        return None, f"🌐 Erreur du service de reconnaissance : {e}"
    except OSError as e:
        return None, f"🎤 Microphone non détecté : {e}. Vérifiez votre connexion matérielle."
    except Exception as e:
        return None, f"❌ Erreur inattendue : {e}"



# INITIALISATION DE L'ÉTAT DE SESSION


if "messages" not in st.session_state:
    st.session_state.messages = []

if "corpus_path" not in st.session_state:
    st.session_state.corpus_path = "/home/claude/corpus.txt"

corpus_path = st.session_state.corpus_path
sentences = load_corpus(corpus_path)
tfidf_vectors = build_tfidf_vectors(sentences) if sentences else []



#  INTERFACE UTILISATEUR
 

# En-tête
st.markdown("# 🎙️ Chatbot Vocal IA")
st.markdown('<p class="subtitle">▸ Reconnaissance Vocale + NLP ◂</p>', unsafe_allow_html=True)

# Sidebar : paramètres
with st.sidebar:
    st.markdown("### ⚙️ Paramètres")
    lang_options = {
        "Français": "fr-FR",
        "English": "en-US",
        "Español": "es-ES",
        "Deutsch": "de-DE"
    }
    selected_lang = st.selectbox("🌍 Langue de reconnaissance", list(lang_options.keys()))
    recognition_lang = lang_options[selected_lang]

    st.markdown("---")
    st.markdown("### 📂 Corpus")
    st.info(f"**Fichier :** `corpus.txt`\n\n**Phrases :** {len(sentences)}")

    if st.button("🗑️ Effacer l'historique"):
        st.session_state.messages = []
        st.rerun()

    st.markdown("---")
    st.markdown("### 📊 Statistiques")
    col_a, col_b = st.columns(2)
    with col_a:
        st.metric("Messages", len(st.session_state.messages))
    with col_b:
        voice_count = sum(1 for m in st.session_state.messages if m.get("type") == "voice")
        st.metric("Vocaux", voice_count)


# ── Zone d'affichage du chat ──────────────────
chat_html = '<div class="chat-container" id="chat-box">'

if not st.session_state.messages:
    chat_html += """
    <div class="welcome-msg">
        🤖 Bienvenue ! Tapez un message ou utilisez votre microphone.<br>
        <small>Posez des questions sur l'IA, le machine learning, Python...</small>
    </div>
    """
else:
    for msg in st.session_state.messages:
        role = msg["role"]
        content = msg["content"]
        input_type = msg.get("type", "text")

        if role == "user":
            badge_class = "badge-voice" if input_type == "voice" else "badge-text"
            badge_label = "🎤 Vocal" if input_type == "voice" else "⌨️ Texte"
            chat_html += f"""
            <div class="msg-user">
                <div>
                    <span class="input-badge {badge_class}">{badge_label}</span>
                    <div class="bubble">{content}</div>
                </div>
            </div>
            """
        else:
            chat_html += f"""
            <div class="msg-bot">
                <div class="bot-icon">🤖</div>
                <div class="bubble">{content}</div>
            </div>
            """

chat_html += "</div>"
st.markdown(chat_html, unsafe_allow_html=True)

# Auto-scroll
st.markdown("""
<script>
    const chatBox = document.getElementById('chat-box');
    if (chatBox) chatBox.scrollTop = chatBox.scrollHeight;
</script>
""", unsafe_allow_html=True)


# ── Zone de saisie texte ──────────────────────
st.markdown("---")
col1, col2 = st.columns([4, 1])

with col1:
    user_text = st.text_input(
        label="Message",
        placeholder="💬 Posez une question ici...",
        label_visibility="collapsed",
        key="text_input"
    )

with col2:
    send_btn = st.button("Envoyer ➤", use_container_width=True)


# ── Traitement de l'entrée texte ──────────────
if send_btn and user_text.strip():
    user_msg = user_text.strip()
    response = chatbot_response(user_msg, sentences, tfidf_vectors)

    st.session_state.messages.append({
        "role": "user",
        "content": user_msg,
        "type": "text"
    })
    st.session_state.messages.append({
        "role": "assistant",
        "content": response,
        "type": "text"
    })
    st.rerun()


# ── Zone de saisie vocale ────────────────────
st.markdown('<p class="separator">— ou utilisez votre microphone —</p>', unsafe_allow_html=True)

col3, col4 = st.columns([1, 3])
with col3:
    st.markdown('<div class="mic-btn">', unsafe_allow_html=True)
    voice_btn = st.button("🎤 Parler", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with col4:
    if voice_btn:
        with st.spinner("🔴 Enregistrement en cours... Parlez maintenant !"):
            transcript, error = transcribe_speech(recognition_lang)

        if error:
            st.error(error)
        elif transcript:
            st.markdown(
                f'<div class="transcript-box">📝 Transcrit : "{transcript}"</div>',
                unsafe_allow_html=True
            )
            response = chatbot_response(transcript, sentences, tfidf_vectors)

            st.session_state.messages.append({
                "role": "user",
                "content": transcript,
                "type": "voice"
            })
            st.session_state.messages.append({
                "role": "assistant",
                "content": response,
                "type": "voice"
            })
            st.rerun()


# ── Information ──────────────────────────────
st.markdown("""
<div class="info-box">
    <strong>💡 Comment utiliser :</strong><br>
    &nbsp;⌨️ <strong>Texte :</strong> Saisissez votre question et cliquez sur "Envoyer"<br>
    &nbsp;🎤 <strong>Vocal :</strong> Cliquez sur "Parler", attendez le spinner, puis parlez clairement<br>
    &nbsp;🌍 <strong>Langue :</strong> Changez la langue de reconnaissance dans le panneau latéral
</div>
""", unsafe_allow_html=True)