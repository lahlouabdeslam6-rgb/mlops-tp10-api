from secrets import token_urlsafe

from fraude import ROOT


if __name__ == "__main__":
    path = ROOT / ".env"
    try:
        with path.open("x", encoding="ascii") as output:
            output.write(f"API_KEY={token_urlsafe(32)}\nDJANGO_SECRET_KEY={token_urlsafe(48)}\n")
    except FileExistsError:
        pass
    print("Configuration locale disponible dans .env.")
