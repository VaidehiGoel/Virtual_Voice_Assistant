import os
from dotenv import load_dotenv

load_dotenv()

AGENT_ID = os.getenv("AGENT_ID")
API_KEY = os.getenv("API_KEY")

from elevenlabs.client import ElevenLabs
from elevenlabs.conversational_ai.conversation import Conversation
from elevenlabs.conversational_ai.default_audio_interface import DefaultAudioInterface
from elevenlabs.types import ConversationConfig

import spotipy
from spotipy.oauth2 import SpotifyOAuth
import os

sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
    client_id=os.getenv("SPOTIFY_CLIENT_ID"),
    client_secret=os.getenv("SPOTIFY_CLIENT_SECRET"),
    redirect_uri=os.getenv("SPOTIFY_REDIRECT_URI"),
    scope="user-modify-playback-state user-read-playback-state"
))

def play_song(song_name: str):
    results = sp.search(q=song_name, limit=1, type="track")
    tracks = results.get("tracks", {}).get("items", [])
    if not tracks:
        return f"Sorry, I couldn’t find {song_name}."

    track_uri = tracks[0]["uri"]
    sp.start_playback(uris=[track_uri])
    return f"Playing {tracks[0]['name']} by {tracks[0]['artists'][0]['name']}"

user_name = "Vaidehi"
schedule = "DSA project due on 17th. DSD lab at 7pm"
prompt = f"You are a helpful assistant. Your interlocutor has the following schedule: {schedule}."
first_message = f"Hello {user_name}, how can I help you today?"

conversation_override = {
    "agent": {
        "prompt": {
            "prompt": prompt,
        },
        "first_message": first_message,
    },
}

config = ConversationConfig(
    conversation_config_override=conversation_override,
    extra_body={},
    dynamic_variables={},
    user_id="user123",
)

client = ElevenLabs(api_key=API_KEY)

conversation = Conversation(
    client,
    AGENT_ID,
    config=config,
    requires_auth=True,
    audio_interface=DefaultAudioInterface(),
)

def print_agent_response(response):
    print(f"Agent: {response}")

def print_interrupted_response(original, corrected):
    print(f"Agent interrupted, truncated response: {corrected}")

def print_user_transcript(transcript):
    print(f"User: {transcript}")

    if "play" in transcript.lower():
        # Try to extract song name after the word "play"
        parts = transcript.lower().split("play", 1)
        if len(parts) > 1:
            song_name = parts[1].strip().title()
            result = play_song(song_name)
            print(f"Agent (Spotify): {result}")

    if transcript.lower().strip() in ["stop", "exit", "quit"]:
        print("Assistant is shutting down...")
        conversation.end_session()
        os._exit(0)

conversation = Conversation(
    client,
    AGENT_ID,
    config=config,
    requires_auth=True,
    audio_interface=DefaultAudioInterface(),
    callback_agent_response=print_agent_response,
    callback_agent_response_correction=print_interrupted_response,
    callback_user_transcript=print_user_transcript,
)

conversation.start_session()