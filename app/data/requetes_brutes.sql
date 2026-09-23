
-- Qui est le commissaire (nom prénom)
SELECT
    nom || ' ' || prenom as nom_complet
FROM
    enqueteurs
WHERE
    grade = 'Commissaire';

-- Le nombre d'enquêteurs dans le commissariat
SELECT
    COUNT(*) as nb_enqueteurs
FROM
    enqueteurs;

-- Le nombre de rapports concluant à un meurtre
SELECT
    COUNT(*) as nb_ccl_meutre
FROM
    rapports
WHERE
    conclusion LIKE '%meurtre%';

-- Le nombre d'affaires dirigées par un 'Inspecteur supérieur'
SELECT
    COUNT(*)
FROM
    affaires aff,
    enqueteurs enq
WHERE
    aff.responsable = enq.matricule
    AND enq.grade = 'Inspecteur supérieur';


-- Quel est le verdict de l'accusé s'appelant Matrin DUPONT
SELECT
    verdict
FROM
    jugements jug,
    suspects sus
WHERE
    jug.accuse = sus.code_suspect
    and sus.nom = 'DUPONT'
    and sus.prenom = 'Martin';

-- La durée moyenne des affaires concernant un suspect né à Paris
-- DATEDIFF(date1, date2) pour la différence entre deux dates
SELECT
    AVG(DATEDIFF(date_cloture, date_ouverture)) as durée
FROM
    affaires aff,
    affaire_suspect afs,
    suspects sus
WHERE
    aff.num_aff = afs.num_aff
    and afs.code_suspect = sus.code_suspect
    and aff.date_cloture is not null
    and sus.lieu_naissance = 'Paris';

-- La description de l'affaire en cours géré par le Commissaire
SELECT
    description
FROM
    enqueteurs enq,
    affaires aff
WHERE
    enq.matricule = aff.responsable
    and enq.grade = 'Commissaire'
    and aff.date_cloture is null;

-- Le nom du rédacteur du rapport ayant un titre commençant par 'Perquisition : RAS'
SELECT
    nom
FROM
    rapports rap,
    enqueteurs enq
WHERE
    rap.redacteur = enq.matricule
    and rap.titre LIKE 'Perquisition : RAS%';

-- Le pourcentage de suspect mineur
SELECT
    (SELECT COUNT(*) FROM suspects WHERE age < 18) *100 / (SELECT COUNT(*) FROM suspects);

-- Combien y a-t-il de cour de justice différente
SELECT
    COUNT(DISTINCT cour)
FROM
    jugements;

-- L'ancienneté moyenne d'un enquêteur inspecteur
SELECT
    AVG(anciennete)
FROM
    enqueteurs
WHERE
    grade = 'Inspecteur';

-- L'âge du suspect le plus jeune portant le même prénom qu'un enquêteur
SELECT
    MIN(age)
FROM
    suspects sus,
    enqueteurs enq
WHERE
    sus.prenom = enq.prenom;

-- Quel est l'écart entre le nombre de femmes et d'hommes suspectés
-- Donné le résultat en valeur absolue
SELECT ABS(nb_f - nb_m) as diff
FROM
(SELECT
    COUNT(*) as nb_f
FROM
    suspects
WHERE
    sexe = 'F') f,
(SELECT
    COUNT(*) as nb_m
FROM
    suspects
WHERE
    sexe = 'M') m;


-- l'email de l'enquêteur ayant un numéro de téléphone commençant par 06 et terminant par 60
SELECT
    email
FROM
    enqueteurs
WHERE
    telephone like '06%60';

-- Le nom de l'enquêteur responsable de l'affaire lié au jugement 10
SELECT
    nom
FROM
    jugements jug,
    affaires aff,
    enqueteurs enq
WHERE
    jug.affaire = aff.num_aff
    and aff.responsable = enq.matricule
    and jug.id_jugement = 10;

-- Y a-t'il un suspect agé de 50 ans ?
SELECT
    *
FROM
    suspects
WHERE
    age = 50;

-- Combien y a-t-il de suspect et d'enquêteur ?
SELECT
    COUNT(*)
FROM
    ((SELECT matricule FROM enqueteurs) UNION (SELECT code_suspect FROM suspects)) as dt;

-- Combien y a-t-il de rapports concernant des affaires avec un jugement ayant pour verdict Relaxé et que tous les suspects étaient agé de plus de 30 ans ?
SELECT
    COUNT(*)
FROM
    jugements jug,
    affaires aff,
    rapports rap
WHERE
    jug.affaire = aff.num_aff
    and rap.affaire = aff.num_aff
    and jug.verdict = 'Relaxé'
    and aff.num_aff not in (SELECT num_aff
                            FROM suspects sus, affaire_suspect afs
                            WHERE sus.code_suspect = afs.code_suspect
                                and sus.age <= 30);
