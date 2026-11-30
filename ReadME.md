# LiveTalk - Live Translator

The persons from one place are unable to conversate with the persons at another place.
This application tries to overcome that limitation.

## Features -- For prototype
- Bengali -> Malayalam Translation
- Malayalam -> Bengali Translation
- Misheard? Feature - Galat sunne par sahi matlab dikhata hai
- No Login, Direct Use
- Dockerized - Kahi bhi chal jayega

## Tech Stack
Python, Flask, HTML, CSS, JavaScript, Docker

## How to Run

### Using Docker 
```bash
docker build -t livetalk-app .
docker run -p 5000:5000 livetalk-app
Phir browser me kholo: http://localhost:5000

### Without Docker
pip install -r requirements.txt
python app.py
Phir browser me kholo: http://127.0.0.1:5000

## How to execute the demo
1. http://localhost:5000 kholo
2. Bengali -> Malayalam select karo
3. Koi phrase dabao - jaise "Amar pet betha korche"
4. Malayalam translation dikhega - "Enikku vayaru vedanikkunnu"
5. Misheard? dabake dikhao - ye hamara unique feature hai

## Example Phrases
Bengali | Malayalam | English
Amar pet betha korche | Enikku vayaru vedanikkunnu | My stomach is paining
Amar jor eseche | Enikku pani undu | I have fever
Eta koto dam? | Ithinu ethra vila? | How much is this?
Ami jol khabo | Enikku vellam venam | I want water

## Future Scope
- Voice Input + Text-to-Speech
- 10 Indian Languages Add Karna
- AI Based Translation
- Offline Mode for Hospitals

## Developed By-
Shrikant Thakur - Idea, Demo & Development

# LiveTalk - Break the wall of Language Limitation.

