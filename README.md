# Cahier des charges et Cas d'utilisation

Disponible ici : https://docs.google.com/document/d/1S1596yIbX7Pp6zKnbAgz4Srzf55TDb4fcGM_r0jG4Xg/edit?usp=sharing

# Pour un meilleur lancement avec uv 

1. Installez uv, ici : https://docs.astral.sh/uv/getting-started/installation/#__tabbed_1_2 
2. uv sync
3. uv run flask --app app.web.routes_auth:create_app run --debug --port 5001

# Choisissez un style de l'application

Modification possible dans le .env avec la variable : 
CSS_MODE=iut/public

# Setup un compte admin : 

Dans le .env : 
    USERNAME_ADMIN=admin_user
    PASSWORD_ADMIN=test


à faire : 

faire les tests
Petit texte afin de donner une idée du classement du joueur : exemple : "vous êtes dans le top 10 ! arrêtez la pause clope !!"
