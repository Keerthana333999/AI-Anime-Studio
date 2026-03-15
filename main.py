import streamlit as st
import boto3
import json
import base64
from PIL import Image
from io import BytesIO

st.set_page_config(page_title="AI Anime Studio", layout="wide")
st.title("🎬 AI Anime Studio")

client = boto3.client("bedrock-runtime", region_name="us-east-1")

# ---------- IMAGE GENERATOR ----------
def generate_image(prompt):
    body = {
        "taskType": "TEXT_IMAGE",
        "textToImageParams": {"text": prompt},
        "imageGenerationConfig": {"numberOfImages": 1, "height": 512, "width": 512},
    }

    response = client.invoke_model(
        modelId="amazon.nova-canvas-v1:0", body=json.dumps(body)
    )

    result = json.loads(response["body"].read())

    if "images" not in result:
        st.error("Image generation failed")
        return None, None

    image_bytes = base64.b64decode(result["images"][0])
    image = Image.open(BytesIO(image_bytes))

    return image, image_bytes

# ---------- CHARACTER SYSTEM ----------
if "char_count" not in st.session_state:
    st.session_state.char_count = 1

def add_character():
    st.session_state.char_count += 1

st.subheader("Characters")
characters = []
for i in range(st.session_state.char_count):
    desc = st.text_input(f"Character {i+1}", max_chars=120, key=f"char{i}")
    characters.append(desc)

st.button("➕ Add Character", on_click=add_character)

character_bible = ", ".join([c for c in characters if c.strip() != ""])

# ---------- MODE SELECT ----------
mode = st.selectbox("Mode", ["Chibi", "Animated Chibi", "Poster", "Manga Page"])

# ---------- CHIBI ----------
if mode == "Chibi":
    if st.button("Generate Chibis"):
        for i, char in enumerate(characters):
            if char.strip() == "":
                continue
            prompt = f"{char}, cute anime chibi, big head small body, kawaii anime style"
            img, img_bytes = generate_image(prompt)
            if img:
                st.image(img)
                st.download_button("Download", img_bytes, f"chibi_{i}.png", key=f"d{i}")

# ---------- ANIMATED CHIBI ----------
elif mode == "Animated Chibi":
    if st.button("Generate Animation Frames"):
        frames = []
        for i in range(4):
            prompt = f"{character_bible}, anime chibi jumping, animation frame {i}, motion pose"
            img, img_bytes = generate_image(prompt)
            if img:
                frames.append(img)
        if frames:
            gif_buffer = BytesIO()
            frames[0].save(
                gif_buffer,
                format="GIF",
                save_all=True,
                append_images=frames[1:],
                duration=200,
                loop=0,
            )
            st.image(gif_buffer)
            st.download_button("Download GIF", gif_buffer.getvalue(), "chibi_animation.gif")

# ---------- POSTER ----------
elif mode == "Poster":
    scene = st.text_input("Poster Scene")
    if st.button("Generate Poster"):
        prompt = f"anime movie poster, characters: {character_bible}, scene: {scene}, cinematic anime lighting"
        img, img_bytes = generate_image(prompt)
        if img:
            st.image(img)
            st.download_button("Download Poster", img_bytes, "poster.png")

# ---------- SINGLE MANGA PAGE ----------
elif mode == "Manga Page":
    plot = st.text_area("Plot for the manga page")
    if st.button("Generate Manga Page"):
        prompt = f"Black and white manga page, characters: {character_bible}, story: {plot}, dramatic manga shading"
        img, img_bytes = generate_image(prompt)
        if img:
            st.image(img, caption="📖 Manga Page", width=512)
            st.download_button("⬇ Download Manga Page", img_bytes, "manga_page.png")