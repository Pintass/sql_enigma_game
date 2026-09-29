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
faire les tests
faire en sorte de garder et lire les nombres de tentatives malgré une déconnexion ! --> ne pas lire le load_puzzles mais le dashboard de chaque équipe lorsque les authentifications seront faites
Couronne dans le classement pour ceux qui réussissent l'énigme King

à faire : 

vérifier la db du joueur pour savoir quelle énigme proposer dans l'accueil
revoir l'attribution des rôles, au lieu de l'avoir en harcoded, regarder avec les rôles présents en db