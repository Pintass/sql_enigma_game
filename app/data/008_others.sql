USE enigma_game;
-- ATTENTION 2 connexions à gérer
-- participant est le compte à utiliser pour l'exécution des requêtes par les utilisateurs (Ils ne peuvent que consulter les tables de jeu)
-- superviseur est le compte à utiliser pour les commandes de modération du jeu

CREATE USER 'participant'@'localhost' IDENTIFIED BY '3708/B0*D73_7F7285143FE';

GRANT SELECT ON enigma_game.enqueteurs TO 'participant'@'localhost';
GRANT SELECT ON enigma_game.affaires TO 'participant'@'localhost';
GRANT SELECT ON enigma_game.suspects TO 'participant'@'localhost';
GRANT SELECT ON enigma_game.affaire_suspect TO 'participant'@'localhost';
GRANT SELECT ON enigma_game.rapports TO 'participant'@'localhost';
GRANT SELECT ON enigma_game.jugements TO 'participant'@'localhost';


CREATE USER 'superviseur'@'localhost' IDENTIFIED BY '2591C712F61C964+DF119/3';

GRANT SELECT, INSERT, UPDATE, DELETE ON enigma_game.* TO 'superviseur'@'localhost';
