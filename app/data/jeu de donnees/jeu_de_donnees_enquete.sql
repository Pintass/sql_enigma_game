START TRANSACTION;
-- ------------------------------------------------------------
-- ENQUETEURS (6 lignes)
-- Un seul Commissaire (Q1), 3 Inspecteurs dont la moyenne
-- d'ancienneté = 5 (Q3), un tel se terminant par 60 (Q10).
-- ------------------------------------------------------------
INSERT INTO enqueteurs (matricule, nom, prenom, telephone, email, anciennete, grade) VALUES
('E001', 'DUPUIS',  'Jean',   '0601020304', 'jean.dupuis@police.fr',   25, 'Commissaire'),
('E002', 'MARTIN',  'Alice',  '0602030405', 'alice.martin@police.fr',   5, 'Inspecteur'),
('E003', 'BERNARD', 'Paul',   '0603040506', 'paul.bernard@police.fr',   7, 'Inspecteur'),
('E004', 'PETIT',   'Sophie', '0604050607', 'sophie.petit@police.fr',  12, 'Inspecteur supérieur'),
('E005', 'ROBERT',  'Marie',  '0622222260', 'marie.robert@police.fr',   3, 'Inspecteur'),
('E006', 'DURAND',  'Luc',    '0605060708', 'luc.durand@police.fr',    15, 'Inspecteur supérieur');

-- ------------------------------------------------------------
-- AFFAIRES (6 lignes, num_aff explicites à partir de 1000)
-- E001 (Commissaire) n'a qu'une seule affaire, ouverte (Q6).
-- E004 + E006 (Inspecteurs supérieurs) ont 3 affaires (Q7).
-- ------------------------------------------------------------
INSERT INTO affaires (num_aff, date_ouverture, date_cloture, lieu_infraction, priorite, description, responsable) VALUES
(1000, '2023-01-10', NULL,         'Paris',     'HAUTE',   'Enquête sur un trafic de stupéfiants dans le 18e arrondissement', 'E001'),
(1001, '2022-05-01', '2022-08-01', 'Lyon',      'MOYENNE', 'Affaire de vol à main armée dans une bijouterie',                 'E004'),
(1002, '2023-02-15', NULL,         'Marseille', 'HAUTE',   'Escroquerie en bande organisée visant des personnes âgées',       'E004'),
(1003, '2021-09-01', '2021-12-01', 'Nice',      'HAUTE',   'Affaire d''homicide volontaire sur la Promenade des Anglais',     'E006'),
(1004, '2023-03-01', '2023-06-01', 'Bordeaux',  'MOYENNE', 'Affaire de cambriolage avec violence',                             'E002'),
(1005, '2022-01-01', '2022-04-10', 'Toulouse',  'BASSE',   'Affaire de recel de marchandises volées',                          'E003');

-- ------------------------------------------------------------
-- SUSPECTS (8 lignes, code_suspect explicites 1 à 8)
-- Un seul suspect de 50 ans (Q4) : code 4.
-- Martin DUPONT = code 1 (Q8).
-- Paul (code 2) et Alice (code 3) partagent leur prénom avec
-- des enquêteurs, min âge = 22 (Q14).
-- 2 mineurs sur 8 => 25% (Q15). 5 hommes / 3 femmes => écart 2 (Q16).
-- Julie FONTAINE (code 7) née à Paris, liée à l'affaire 1005 (Q17).
-- ------------------------------------------------------------
INSERT INTO suspects (code_suspect, nom, prenom, age, nationalite, lieu_naissance, sexe) VALUES
(1, 'DUPONT',    'Martin',  35, 'Française', 'Lyon',     'M'),
(2, 'LEFEVRE',   'Paul',    22, 'Française', 'Nantes',   'M'),
(3, 'MOREAU',    'Alice',   45, 'Française', 'Marseille','F'),
(4, 'PETIT',     'Marc',    50, 'Française', 'Lille',    'M'),
(5, 'GIRARD',    'Claire',  17, 'Française', 'Toulouse', 'F'),
(6, 'ROUX',      'Thomas',  16, 'Française', 'Nice',     'M'),
(7, 'FONTAINE',  'Julie',   30, 'Française', 'Paris',    'F'),
(8, 'CHEVALIER', 'Nicolas', 28, 'Française', 'Bordeaux', 'M');

-- ------------------------------------------------------------
-- AFFAIRE_SUSPECT (liens many-to-many)
-- ------------------------------------------------------------
INSERT INTO affaire_suspect (num_aff, code_suspect) VALUES
(1000, 2),
(1000, 5),
(1001, 3),
(1002, 4),
(1003, 8),
(1003, 6),
(1004, 1),
(1005, 7);

-- ------------------------------------------------------------
-- RAPPORTS (num_rapport explicites à partir de 10000)
-- 2 rapports contiennent "meurtre" dans la conclusion (Q5).
-- Un seul rapport "Perquisition : RAS..." rédigé par E003 (Q9).
-- ------------------------------------------------------------
INSERT INTO rapports (num_rapport, titre, date, contenu, conclusion, redacteur, affaire) VALUES
(10000, 'Interrogatoire du suspect Dupont',              '2023-06-05', 'Le suspect a été interrogé pendant deux heures concernant le cambriolage.', 'Le suspect avoue avoir commis un meurtre lors du cambriolage', 'E002', 1004),
(10001, 'Constat de scène de crime',                     '2021-09-05', 'Analyse de la scène et des indices retrouvés sur place.',                   'Confirmation d''un meurtre par arme blanche',                   'E006', 1003),
(10002, 'Perquisition : RAS suite à contrôle domicile',  '2023-03-05', 'Perquisition menée au domicile du suspect, aucun élément saisi.',          'Aucun élément trouvé',                                          'E003', 1005),
(10003, 'Audition du témoin',                            '2022-05-10', 'Le témoin confirme avoir vu les suspects sur les lieux.',                   'Témoignage confirmant le vol',                                  'E004', 1001),
(10004, 'Rapport d''enquête préliminaire',               '2023-01-15', 'Premiers éléments recueillis sur l''affaire d''escroquerie.',               'Suspicion confirmée d''escroquerie',                            'E004', 1002),
(10005, 'Rapport de surveillance',                       '2023-02-01', 'Surveillance effectuée sur le secteur signalé.',                            'Aucune infraction constatée',                                   'E001', 1000);

-- ------------------------------------------------------------
-- JUGEMENTS (id_jugement explicites, dont l'id 10 requis par Q13)
-- Martin DUPONT (code 1) -> verdict "Coupable" (Q8).
-- 4 cours différentes utilisées (Q11).
-- id_jugement = 10 -> affaire 1003 -> responsable E006 "Durand" (Q13).
-- ------------------------------------------------------------
INSERT INTO jugements (id_jugement, date, cour, verdict, accuse, affaire) VALUES
(1,  '2023-07-01', 'Cour d''assises',        'Coupable',     1, 1004),
(2,  '2023-08-15', 'Tribunal correctionnel', 'Non coupable', 2, 1000),
(3,  '2022-09-01', 'Tribunal de police',     'Relaxé',       3, 1001),
(4,  '2023-04-01', 'Cour d''assises',        'Sans suite',   4, 1002),
(10, '2022-01-01', 'Tribunal judiciaire',    'Coupable',     8, 1003);

COMMIT;