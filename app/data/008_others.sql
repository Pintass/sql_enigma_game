USE enigma_game;
-- ATTENTION 2 connexions à gérer
-- participant est le compte à utiliser pour l'exécution des requêtes par les utilisateurs (Ils ne peuvent que consulter les tables de jeu)
-- superviseur est le compte à utiliser pour les commandes de modération du jeu

CREATE USER 'participant'@'%' IDENTIFIED BY '3708/B0*D73_7F7285143FE';

GRANT SELECT ON enigma_game.enqueteurs TO 'participant'@'%';
GRANT SELECT ON enigma_game.affaires TO 'participant'@'%';
GRANT SELECT ON enigma_game.suspects TO 'participant'@'%';
GRANT SELECT ON enigma_game.affaire_suspect TO 'participant'@'%';
GRANT SELECT ON enigma_game.rapports TO 'participant'@'%';
GRANT SELECT ON enigma_game.jugements TO 'participant'@'%';


CREATE USER 'superviseur'@'%' IDENTIFIED BY '2591C712F61C964+DF119/3';

GRANT SELECT, INSERT, UPDATE, DELETE ON enigma_game.* TO 'superviseur'@'%';
GRANT EXECUTE ON PROCEDURE enigma_game.questions_err_suppl TO 'superviseur'@'%';
GRANT EXECUTE ON FUNCTION enigma_game.fscore_order TO 'superviseur'@'%';