DROP DATABASE IF EXISTS enigma_game;

CREATE DATABASE enigma_game
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;
USE enigma_game;


-- Pas de Tablespace (simplicité)
-- Exécuter les fichiers sql dans l'ordre annoté puis les fichiers du jeu de données
-- Exécuter la fonction insertion_groupe de for_connexion.py pour créer les comptes dans la table des groupes
-- TODO Remplir les réponses au questions dans les inserts