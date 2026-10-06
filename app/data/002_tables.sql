USE enigma_game;

-- Création des contraintes au niveau des tables directement pour plus de simplicité

-- Cardinalité de jointure
-- enqueteurs 0,n - 1,1 affaires
-- enqueterus 0,n - 1,1 rapports
-- affaires 0,n - 0,n suspects
-- affaires 0,n - 1,1 rapports
-- affaires 0,n - 1,1 jugement
-- suspects 0,n - 1,1 jugement

CREATE TABLE enqueteurs (
    matricule VARCHAR(30) PRIMARY KEY,
    nom VARCHAR(30) NOT NULL,
    prenom VARCHAR(30) NOT NULL,
    telephone VARCHAR(20) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE CHECK (email LIKE '%_@_%._%'),
    anciennete INTEGER CHECK ( anciennete > 0 ),
    grade ENUM('Inspecteur', 'Inspecteur supérieur', 'Commissaire') NOT NULL
)ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE utf8mb4_unicode_ci
COMMENT = 'Table des enquêteurs du commissariat, les enquêteurs agissent et dirigent les enquêtes';


CREATE TABLE affaires (
    num_aff INT AUTO_INCREMENT PRIMARY KEY,
    date_ouverture DATE DEFAULT CURRENT_DATE(),
    date_cloture DATE DEFAULT NULL,
    lieu_infraction VARCHAR(100),
    priorite ENUM('HAUTE', 'MOYENNE', 'BASSE') NOT NULL,
    description TEXT,
    responsable VARCHAR(30) NOT NULL,
    CONSTRAINT fk_affaires_responsable
        FOREIGN KEY (responsable) REFERENCES enqueteurs(matricule)
            ON UPDATE CASCADE
            ON DELETE NO ACTION
)ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE utf8mb4_unicode_ci
COMMENT = 'Table des affaires, c''est elles qui organisent les enquêtes';

ALTER TABLE affaires AUTO_INCREMENT = 1000;


CREATE TABLE suspects (
    code_suspect INT AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(30),
    prenom VARCHAR(30),
    age INT CHECK ( age > 0 and age < 125 ),
    nationalite VARCHAR(50),
    lieu_naissance VARCHAR(50),
    sexe ENUM('F', 'M')
)ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE utf8mb4_unicode_ci
COMMENT = 'Table des suspects, ce sont les personnes qui sont intérrogées, ';


CREATE TABLE affaire_suspect (
    num_aff INT,
    code_suspect INT,
    PRIMARY KEY (num_aff, code_suspect),
    CONSTRAINT fk_affaire_suspect_affaire
        FOREIGN KEY (num_aff) REFERENCES affaires(num_aff)
            ON UPDATE RESTRICT
            ON DELETE CASCADE,
    CONSTRAINT fk_affaire_suspect_code_suspect
        FOREIGN KEY (code_suspect) REFERENCES suspects(code_suspect)
            ON UPDATE CASCADE
            ON DELETE CASCADE
)ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE utf8mb4_unicode_ci
COMMENT = 'Table de correspondance regroupant les suspect d''une affaire';


CREATE TABLE rapports (
    num_rapport BIGINT AUTO_INCREMENT PRIMARY KEY,
    titre VARCHAR(255) NOT NULL,
    date DATE NOT NULL DEFAULT NOW(),
    contenu TEXT NOT NULL,
    conclusion VARCHAR(255),
    redacteur VARCHAR(30) NOT NULL,
    affaire INT NOT NULL,
    CONSTRAINT fk_rapports_redacteur
        FOREIGN KEY (redacteur) REFERENCES enqueteurs(matricule)
            ON UPDATE CASCADE
            ON DELETE NO ACTION,
    CONSTRAINT fk_rapports_affaire
        FOREIGN KEY (affaire) REFERENCES affaires(num_aff)
            ON UPDATE RESTRICT
            ON DELETE CASCADE
)ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE utf8mb4_unicode_ci
COMMENT = 'Table des rapport, il sont rédigés lors des interpéllations, des perquisitions, des intérrogatoires et de toutes opérations de police';

ALTER TABLE rapports AUTO_INCREMENT = 10000;


CREATE TABLE jugements (
    id_jugement BIGINT AUTO_INCREMENT PRIMARY KEY,
    date DATE NOT NULL DEFAULT NOW(),
    cour ENUM('Tribunal de police', 'Tribunal correctionnel', 'Cour d''assises', 'Tribunal judiciaire', 'Tribunal de Commerce', 'Conseil de Prud''hommes') NOT NULL,
    verdict ENUM('Coupable', 'Non coupable', 'Relaxé', 'Sans suite'),
    accuse INT NOT NULL,
    affaire INT NOT NULL,
    CONSTRAINT fk_jugements_accuse
        FOREIGN KEY (accuse) REFERENCES suspects(code_suspect)
            ON UPDATE CASCADE
            ON DELETE CASCADE,
    CONSTRAINT fk_jugements_affaire
        FOREIGN KEY (affaire) REFERENCES affaires(num_aff)
            ON UPDATE RESTRICT
            ON DELETE RESTRICT
)ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE utf8mb4_unicode_ci
COMMENT = 'Table des jugements, donne la décision du juge sur une affaire terminé';


CREATE TABLE groupes (
    nom VARCHAR(20) PRIMARY KEY,
    mdp TEXT NOT NULL,
    statut ENUM('ACTIF', 'INACTIF'),
    type ENUM('PARTICIPANT', 'SUPERVISEUR'),
    date_creation DATE DEFAULT NOW(),
    bonus INT DEFAULT 0
)ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE utf8mb4_unicode_ci
COMMENT = 'Table des groupes qui se connectent pour jouer';

CREATE TABLE questions (
    num SMALLINT AUTO_INCREMENT PRIMARY KEY,
    titre VARCHAR(255),
    entete TEXT,
    question TEXT NOT NULL,
    reponse TEXT NOT NULL,
    rq TEXT NOT NULL,
    indice VARCHAR(255),
    niveau ENUM('FACILE', 'MOYEN', 'DIFFICILE', 'HARDCORE') NOT NULL
)ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE utf8mb4_unicode_ci
COMMENT = 'Table des énigmes à résoudre';

CREATE TABLE utilisation (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    dt DATETIME DEFAULT NOW(),
    gr VARCHAR(20),
    rq TEXT
)ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE utf8mb4_unicode_ci
COMMENT = 'Table des tentatives';

-- BOOLEAN 0 for false and 1 for true
CREATE TABLE reponses (
    nom VARCHAR(20),
    num SMALLINT,
    reussit BOOLEAN DEFAULT 0 CHECK ( reussit in (0,1) ),
    nb_err TINYINT DEFAULT 0 CHECK ( nb_err >= 0 and nb_err <= 3 ),
    pt_gain TINYINT DEFAULT 0 CHECK ( pt_gain >= 0 ),
    indice_utl BOOLEAN DEFAULT 0 CHECK ( indice_utl in (0,1) ),
    PRIMARY KEY (nom, num),
    CONSTRAINT fk_reponse_nom
        FOREIGN KEY (nom) REFERENCES groupes(nom)
            ON UPDATE CASCADE
            ON DELETE CASCADE,
    CONSTRAINT fk_reponse_num
        FOREIGN KEY (num) REFERENCES questions(num)
            ON UPDATE CASCADE
            ON DELETE CASCADE
)ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE utf8mb4_unicode_ci
COMMENT = 'Table de resolution des énigmes - gain en point';