# 🐍 s29948-python-game

![CI](https://github.com/PPY-2025/s29948-python-game/actions/workflows/ci.yml/badge.svg)

## 🔧 Wymagania
- Zainstalowane biblioteki:
  - **pygame**
  - **pymongo**
  - **flask**
  - **flask-cors**
- Baza danych: **MongoDB Atlas** 
  - Należy skonfigurować plik ```db_login.conf```, 
  korzystając z szablonu dostępnego w pliku ```db_login_template.conf``` i umieścić go w katalogu głównym projektu.
  - Struktura klastra: 
    - Baza danych: **Snake**
    - Kolekcje: **Players** i **Scores**.

## ▶️ Uruchamianie gry

- Uruchamiamy **main.py** w terminalu za pomocą polecenia:

```python main.py```

Domyślnie program uruchamia się w trybie webowym.

- Aby uruchomić grę w trybie testowym (prototypowym, okienkowym z użyciem Pygame), dodaj opcję ```-test```:

```python main.py -test```

## 🐳 Użycie Dockera

1. Pobranie z Docker Hub

Obraz gry jest dostępny publicznie na Docker Hub:

```
docker pull kondej/snake-game
docker run -p 5000:5000 kondej/snake-game
```

2. Budowanie lokalnego obrazu

Możesz też zbudować obraz Dockera lokalnie:

```
docker build -t snake-game .
docker run -p 5000:5000 snake-game
```

Aplikacja będzie dostępna pod adresem: `http://localhost:5000`

🌐 Wersja online

Gra jest dostępna również online dzięki użyciu platformy Railway:

- https://snake-game-production-861b.up.railway.app/

## 🛠️ CI/CD – GitHub Actions

W repozytorium znajduje się pipeline CI/CD oparty na GitHub Actions:

- Uruchamiany automatycznie przy `push` i `pull_request` na gałąź `main`
- Wykonuje:
  - instalację zależności (`pip install -r requirements.txt`)
  - testy jednostkowe (`pytest`)
  - budowanie obrazu Dockera (`docker build`)

## 🎮 Sterowanie
- Sterowanie wężem: **strzałki kierunkowe**