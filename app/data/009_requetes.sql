USE enigma_game;

TRUNCATE questions;
-- FACILE
INSERT INTO questions (question, reponse, rq, indice, niveau)
VALUES (
'Qui est le commissaire ? Ecrire dans la réponse le nom prénom.',
'',
'SELECT
    nom || '' '' || prenom as nom_complet
FROM
    enqueteurs
WHERE
    grade = ''Commissaire'';',
'Utiliser un condition pour ne garder que le grade voulu.',
'FACILE'
);

INSERT INTO questions (question, reponse, rq, indice, niveau)
VALUES (
'Combien y-a-t''il d''enquêteurs dans le commissariat ?',
'',
'SELECT
    COUNT(*) as nb_enqueteurs
FROM
    enqueteurs;',
'Utiliser un agrégat pour compter le nombre d''enqueteur.',
'FACILE'
       );

INSERT INTO questions (question, reponse, rq, indice, niveau)
VALUES (
'Quel est l''ancienneté moyenne d''un enquêteur inspecteur ?',
'',
'SELECT
    AVG(anciennete)
FROM
    enqueteurs
WHERE
    grade = ''Inspecteur'';',
'Utiliser un agrégat pour calculer la moyenne.',
'FACILE'
);

INSERT INTO questions (question, reponse, rq, indice, niveau)
VALUES (
'Y a-t''il un suspect agé de 50 ans ? Laisser la réponse final vide s''il n''y en a pas.',
'',
'SELECT
    *
FROM
    suspects
WHERE
    age = 50;',
'Utiliser une condition sur l''age pour trouver un suspect de 50 ans.',
'FACILE'
);




-- MOYEN
INSERT INTO questions (question, reponse, rq, indice, niveau)
VALUES (
'Combien de rapports concluent à un meurtre ?',
'',
'SELECT
    COUNT(*) as nb_ccl_meutre
FROM
     rapports
WHERE
     conclusion LIKE ''%meurtre%'';',
'Utiliser un LIKE pour chercher dans textes de conclusion des rapports.',
'MOYEN'
);

INSERT INTO questions (question, reponse, rq, indice, niveau)
VALUES (
'Quelle est la description de l''affaire en cours géré par le Commissaire ?',
'',
'SELECT
    description
FROM
    enqueteurs enq,
    affaires aff
WHERE
    enq.matricule = aff.responsable
    and enq.grade = ''Commissaire''
    and aff.date_cloture is null;',
'Une affaire en cour ne possède pas de date de fin.',
'MOYEN'
);

INSERT INTO questions (question, reponse, rq, indice, niveau)
VALUES (
'Quel est le nombre d''affaires dirigées par un ''Inspecteur supérieur'' ?',
'',
'SELECT
    COUNT(*)
FROM
    affaires aff,
    enqueteurs enq
WHERE
    aff.responsable = enq.matricule
    AND enq.grade = ''Inspecteur supérieur'';',
'Une affaire en cour ne possède pas de date de fin.',
'MOYEN'
);

INSERT INTO questions (question, reponse, rq, indice, niveau)
VALUES (
'Quel est le verdict du jugement de l''accusé s''appelant Matrin DUPONT ?',
'',
'SELECT
    verdict
FROM
    jugements jug,
    suspects sus
WHERE
    jug.accuse = sus.code_suspect
    and sus.nom = ''DUPONT''
    and sus.prenom = ''Martin'';',
'Une affaire en cour ne possède pas de date de fin.',
'MOYEN'
);

INSERT INTO questions (question, reponse, rq, indice, niveau)
VALUES (
'Quel est Le nom du rédacteur du rapport ayant un titre commençant par ''Perquisition : RAS'' ?',
'',
'SELECT
    nom
FROM
    rapports rap,
    enqueteurs enq
WHERE
    rap.redacteur = enq.matricule
    and rap.titre LIKE ''Perquisition : RAS%'';',
'Utiliser la commande LIKE pour rechercher dans une chaine de caractère.',
'MOYEN'
);


INSERT INTO questions (question, reponse, rq, indice, niveau)
VALUES (
'Quel est l''email de l''enquêteur ayant un numéro de téléphone commençant par 06 et terminant par 60 ?',
'',
'SELECT
    email
FROM
    enqueteurs
WHERE
    telephone like ''06%60'';',
'Utiliser la commande LIKE pour rechercher dans une chaine de caractère.',
'MOYEN'
);

INSERT INTO questions (question, reponse, rq, indice, niveau)
VALUES (
'Combien y a-t-il de cour de justice différente ?',
'',
'SELECT
    COUNT(DISTINCT cour)
FROM
    jugements;',
'Utiliser la commande DISTINCT pour éliminer les doublons.',
'MOYEN'
);

INSERT INTO questions (question, reponse, rq, indice, niveau)
VALUES (
'Combien y a-t-il de suspect et d''enquêteur ?',
'',
'SELECT
    COUNT(*)
FROM
    ((SELECT matricule FROM enqueteurs) UNION (SELECT code_suspect FROM suspects)) as dt;',
'Utiliser un opérateur ensembliste pour regrouper le résultat des enquêteurs et des suspects.',
'MOYEN'
);

INSERT INTO questions (question, reponse, rq, indice, niveau)
VALUES (
'Quel est le nom de l''enquêteur responsable de l''affaire lié au jugement 10 ?',
'',
'SELECT
    nom
FROM
    jugements jug,
    affaires aff,
    enqueteurs enq
WHERE
    jug.affaire = aff.num_aff
    and aff.responsable = enq.matricule
    and jug.id_jugement = 10;',
'Utiliser la deux jointures pour passer du jugement aux enquêteurs.',
'MOYEN'
);

INSERT INTO questions (question, reponse, rq, indice, niveau)
VALUES (
'Quel est l''âge du suspect le plus jeune portant le même prénom qu''un enquêteur ?',
'',
'SELECT
    MIN(age)
FROM
    suspects sus,
    enqueteurs enq
WHERE
    sus.prenom = enq.prenom;',
'Utiliser un condition de jointure sur les prenom;',
'MOYEN'
);


-- DIFFICILE
INSERT INTO questions (question, reponse, rq, indice, niveau)
VALUES (
'Quel est le pourcentage de suspect mineur ?',
'',
'SELECT
    (SELECT COUNT(*) FROM suspects WHERE age < 18) *100 (SELECT COUNT(*) FROM suspects);',
'La clause FROM n''est pas obligatoire dans MySQL. Utiliser deux requêtes pour obtenir les nombre afin de calculer le pourcentage. Par exemple SELECT 1 + 2 as résultat; Renvoie comme résultat 3',
'DIFFICILE'
);

INSERT INTO questions (question, reponse, rq, indice, niveau)
VALUES (
'Quel est l''écart entre le nombre de femmes et d''hommes suspectés ? Donner le résultat en valeur absolue. Par exemple SELECT 1 + 2 as résultat; Renvoie comme résultat 3.',
'',
'SELECT ABS(
    (SELECT COUNT(*) as nb_f
    FROM suspects
    WHERE sexe = ''F'')
    -
    (SELECT COUNT(*) as nb_m
    FROM suspects
    WHERE sexe = ''M''));',
'La clause FROM n''est pas obligatoire dans MySQL. Calculer grâce à deux requêtes le nombre de fille et de garçon.',
'DIFFICILE'
);

INSERT INTO questions (question, reponse, rq, indice, niveau)
VALUES (
'Quelle est La durée moyenne des affaires concernant un suspect né à Paris ? Utiliser DATEDIFF(date1, date2) pour avoir la différence entre deux dates.',
'',
'SELECT
    AVG(DATEDIFF(date_cloture, date_ouverture)) as durée
FROM
    affaires aff,
    affaire_suspect afs,
    suspects sus
WHERE
    aff.num_aff = afs.num_aff
    and afs.code_suspect = sus.code_suspect
    and aff.date_cloture is not null
    and sus.lieu_naissance = ''Paris'';',
'Utiliser un agrégat sur la différence des entre les deux dates.',
'DIFFICILE'
);

INSERT INTO questions (question, reponse, rq, indice, niveau)
VALUES (
'Combien y-a-il de rapports concernant des suspects jugés avec un verdict ''Relaxé''?',
'',
'SELECT
    COUNT(*)
FROM
    jugements jug,
    affaires aff,
    rapports rap
WHERE
    jug.affaire = aff.num_aff
    and rap.affaire = aff.num_aff
    and jug.verdict = ''Relaxé''
    and aff.num_aff not in (SELECT num_aff
                            FROM suspects sus, affaire_suspect afs
                            WHERE sus.code_suspect = afs.code_suspect
                                and sus.age <= 30);
',
'Dans une affaires, il est possible que tout les suspects ne soit pas jugés. Utiliser une sous-requête pour déterminé que tout les suspect étaient agé de plus de 30 ans.',
'DIFFICILE'
);

COMMIT;