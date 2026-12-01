Retrieval Augmented Generation System
= suchunterstutzter texterstellung

Retrieval-Augmented Generation (RAG) lässt sich am besten mit „suchunterstützter Texterstellung“ übersetzen. Es besteht aus drei Teilen:

Retrieval (Suchen/Abrufen): Das System durchsucht einen Haufen Dokumente nach Sätzen, die zur Frage passen (wie eine Suchmaschine).

Augmented (Erweitert): Das gefundene Wissen wird der eigentlichen KI als Hilfestellung übergeben.

Generation (Erzeugen): Die KI formuliert aus diesem zugesteckten Wissen eine verständliche Antwort.

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt


pip freeze > requirements.txt

source .venv/bin/activate
export HF_HOME="/goinfre/$USER/.cache/huggingface"

export HF_HOME="/goinfre/sabo-gla/RAG_against_the_machine/hf_cache"
