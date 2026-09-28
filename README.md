# Cahier des charges et Cas d'utilisation

Disponible ici : https://docs.google.com/document/d/1S1596yIbX7Pp6zKnbAgz4Srzf55TDb4fcGM_r0jG4Xg/edit?usp=sharing

# Pour un meilleur lancement avec uv 

1. Installez uv, ici : https://docs.astral.sh/uv/getting-started/installation/#__tabbed_1_2 
2. uv sync
3. uv run flask --app app.web.routes_auth:create_app run --debug --port 5001

# Choisissez un style de l'application

Modification possible dans le .env avec la variable : 
CSS_MODE=iut/public

Points par énigmes
titres et descriptions qui arrivent côté db
faire les tests
panel création d'équipes
faire en sorte de garder et lire les nombres de tentatives malgré une déconnexion ! --> ne pas lire le load_puzzles mais le dashboard de chaque équipe lorsque les authentifications seront faites
mode css IUT vs Répo public
Couronne dans le classement pour ceux qui réussissent l'énigme King



bug à tester = nombre d'enigmes sur le classement