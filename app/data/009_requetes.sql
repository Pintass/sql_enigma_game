USE enigma_game;

-- FACILE
INSERT INTO questions (titre, entete, question, reponse, rq, indice, niveau)
VALUES (
'Retrouver le commissaire',
'Le commissaire est le chef du commissariat, allez vous réussir à le retrouver parmi tout les enquêteurs ?',
'Qui est le commissaire ? Ecrire dans la réponse le nom prénom.',
'DUPUIS Jean',
'SELECT
    CONCAT(nom,'' '',prenom) as nom_complet
FROM
    enqueteurs
WHERE
    grade = ''Commissaire'';',
'Utiliser une condition pour ne garder que le grade voulu.',
'FACILE'
);

INSERT INTO questions (titre, entete, question, reponse, rq, indice, niveau)
VALUES (
'Effectif du commissariat',
'Pour organiser les équipes de terrain pour la semaine, l''enquêteur en chef a besoin de connaître précisément l''effectif total du commissariat, tous grades confondus.',
'Combien y-a-t''il d''enquêteurs dans le commissariat ?',
'86',
'SELECT
    COUNT(*) as nb_enqueteurs
FROM
    enqueteurs;',
'Utiliser un agrégat pour compter le nombre d''enqueteur.',
'FACILE'
       );

INSERT INTO questions (titre, entete, question, reponse, rq, indice, niveau)
VALUES (
'Expérience des inspecteurs',
'Afin de calculer la prime d''ancienneté qui à pour base la moyenne d''age de chaque grade, l''enquêteur en chef vous demande de calculer l''ancienneté moyenne des enquêteurs du grade d''Inspecteur.',
'Quel est l''ancienneté moyenne d''un enquêteur inspecteur ? Arrondir à l''unité près.',
'16',
'SELECT
    AVG(anciennete)
FROM
    enqueteurs
WHERE
    grade = ''Inspecteur'';',
'Utiliser un agrégat pour calculer la moyenne.',
'FACILE'
);

INSERT INTO questions (titre, entete, question, reponse, rq, indice, niveau)
VALUES (
'Un suspect quinquagénaire ?',
'Un témoin affirme avoir aperçu un individu d''une cinquantaine d''années rôder près de la scène de crime. L''enquêteur en chef vous demande de vérifier dans le fichier des suspects si l''un d''eux correspond exactement à cet âge.',
'Y a-t''il un suspect agé de 50 ans ? Répondre par ''oui'' ou pas ''non''.',
'oui',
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
INSERT INTO questions (titre, entete, question, reponse, rq, indice, niveau)
VALUES (
'Bilan des meurtres',
'Pour dresser un état des lieux de la criminalité locale à présenter à la presse, il faut comptabiliser les rapports dont la conclusion évoque un meurtre.',
'Combien de rapports concluent à un meurtre ?',
'9',
'SELECT
    COUNT(*) as nb_ccl_meutre
FROM
     rapports
WHERE
     conclusion LIKE ''%meurtre%'';',
'Utiliser un LIKE pour chercher dans textes de conclusion des rapports.',
'MOYEN'
);

INSERT INTO questions (titre, entete, question, reponse, rq, indice, niveau)
VALUES (
'L''affaire du commissaire',
'Le commissaire supervise personnellement un dossier sensible, toujours ouvert à ce jour. L''enquêteur en chef souhaite que vous retrouviez la description de cette affaire afin de donner un coup de main au commissaire.',
'Quelle est la description de l''affaire en cours géré par le Commissaire ?',
'Enquête sur un trafic de stupéfiants dans le 18e arrondissement',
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

INSERT INTO questions (titre, entete, question, reponse, rq, indice, niveau)
VALUES (
'Dossiers des inspecteurs supérieurs',
'Dans le cadre de la réunion de service hebdomadaire, l''enquêteur en chef veut savoir combien de dossiers sont actuellement sous la responsabilité des ''Inspecteurs supérieurs''.',
'Quel est le nombre d''affaires dirigées par un ''Inspecteur supérieur'' ?',
'27',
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

INSERT INTO questions (titre, entete, question, reponse, rq, indice, niveau)
VALUES (
'Le sort de Martin DUPONT',
'Le nom de Martin DUPONT revient sans cesse dans les couloirs du tribunal ces derniers jours. L''enquêteur en chef vous demande de consulter les minutes du jugement pour connaître le verdict prononcé à son encontre.',
'Quel est le verdict du jugement de l''accusé s''appelant Matrin DUPONT ?',
'Coupable',
'SELECT
    verdict
FROM
    jugements jug,
    suspects sus
WHERE
    jug.accuse = sus.code_suspect
    and sus.nom = ''DUPONT''
    and sus.prenom = ''Martin'';',
'Utiliser une jointure pour lier les jugements et les suspects afin de conditionner le nom et prénom.',
'MOYEN'
);

INSERT INTO questions (titre, entete, question, reponse, rq, indice, niveau)
VALUES (
'Perquisition sans résultat',
'Une perquisition a été menée récemment sans qu''aucun élément n''ait été découvert sur place. L''enquêteur en chef veut identifier le collègue qui a rédigé ce rapport resté sans suite.',
'Quel est le nom du rédacteur du rapport ayant son titre commençant par ''Perquisition : RAS'' ?',
'Bernard',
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


INSERT INTO questions (titre, entete, question, reponse, rq, indice, niveau)
VALUES (
'Contacter le bon enquêteur',
'Une sources anonyme cherche à joindre un enquêteur précis, dont il ne connaît que le début et la fin du numéro de téléphone. Aidez-le en retrouvant l''adresse e-mail correspondante.',
'Quel est l''email de l''enquêteur ayant un numéro de téléphone commençant par 06 et terminant par 60 ?',
'marie.robert@police.fr',
'SELECT
    email
FROM
    enqueteurs
WHERE
    telephone like ''06%60'';',
'Utiliser la commande LIKE pour rechercher dans une chaine de caractère.',
'MOYEN'
);

INSERT INTO questions (titre, entete, question, reponse, rq, indice, niveau)
VALUES (
'Panorama des juridictions',
'Les affaires jugées ne passent pas toutes devant le même tribunal. Pour un rapport statistique, l''enquêteur en chef souhaite connaître le nombre de juridictions distinctes ayant traité des dossiers du commissariat.',
'Combien y a-t-il de cour de justice différente ?',
'6',
'SELECT
    COUNT(DISTINCT cour)
FROM
    jugements;',
'Utiliser la commande DISTINCT pour éliminer les doublons.',
'MOYEN'
);

INSERT INTO questions (titre, entete, question, reponse, rq, indice, niveau)
VALUES (
'Recensement général',
'Pour un audit administratif demandé par la préfecture, il faut fournir un décompte global de toutes les personnes fichées au commissariat, qu''elles soient enquêteurs ou suspects.',
'Combien y a-t-il de suspect et d''enquêteur ?',
'254',
'SELECT
    COUNT(*)
FROM
    ((SELECT matricule FROM enqueteurs) UNION (SELECT code_suspect FROM suspects)) as dt;',
'Utiliser un opérateur ensembliste pour regrouper le résultat des enquêteurs et des suspects.',
'MOYEN'
);

INSERT INTO questions (titre, entete, question, reponse, rq, indice, niveau)
VALUES (
'Retour sur le jugement n°10',
'Le dossier du jugement numéro 10 refait surface. L''enquêteur en chef veut retrouver le nom du collègue qui dirigeait l''affaire concernée pour en parler de vive voix.',
'Quel est le nom de l''enquêteur responsable de l''affaire lié au jugement 10 ?',
'DURAND',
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

INSERT INTO questions (titre, entete, question, reponse, rq, indice, niveau)
VALUES (
'Homonymes troublants',
'En consultant les dossiers, vous remarquez que certains suspects portent le même prénom que des membres de l''équipe d''enquêteurs. Parmi ces homonymes, l''enquêteur en chef veut connaître l''âge du plus jeune.',
'Quel est l''âge du suspect le plus jeune portant le même prénom qu''un enquêteur ?',
'16',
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
INSERT INTO questions (titre, entete, question, reponse, rq, indice, niveau)
VALUES (
'Part des mineurs suspectés',
'La brigade des mineurs souhaite dresser un état des lieux avant sa prochaine campagne de prévention. L''enquêteur en chef vous demande de calculer la proportion de suspects n''ayant pas encore atteint la majorité.',
'Quel est le pourcentage de suspect mineur ? Écrire le résultat avec un point et non une virgule.',
'6.5476',
'SELECT
    (SELECT COUNT(*) FROM suspects WHERE age < 18) *100 / (SELECT COUNT(*) FROM suspects) as prctg;',
'La clause FROM n''est pas obligatoire dans MySQL. Utiliser deux requêtes pour obtenir les nombre afin de calculer le pourcentage. Par exemple SELECT 1 + 2 as résultat; Renvoie comme résultat 3',
'DIFFICILE'
);


INSERT INTO questions (titre, entete, question, reponse, rq, indice, niveau)
VALUES (
'Répartition hommes-femmes',
'Dans le cadre d''une étude statistique interne sur le profil des personnes suspectées, l''enquêteur en chef vous demande de mesurer l''écart entre le nombre de suspects de sexe masculin et féminin.',
'Quel est l''écart entre le nombre de femmes et d''hommes suspectés ? Donner le résultat en valeur absolue. Par exemple SELECT 1 + 2 as résultat; Renvoie comme résultat 3.',
'6',
'SELECT ABS(
    (SELECT COUNT(*) as nb_f
    FROM suspects
    WHERE sexe = ''F'')
    -
    (SELECT COUNT(*) as nb_m
    FROM suspects
    WHERE sexe = ''M'')) as ecart;',
'La clause FROM n''est pas obligatoire dans MySQL. Calculer grâce à deux requêtes le nombre de fille et de garçon.',
'DIFFICILE'
);

INSERT INTO questions (titre, entete, question, reponse, rq, indice, niveau)
VALUES (
'Durée des enquêtes parisiennes',
'Le préfet s''interroge sur l''efficacité du commissariat concernant les affaires impliquant des suspects nés dans la capitale. L''enquêteur en chef vous confie le calcul de la durée moyenne de traitement de ces dossiers, une fois clôturés.',
'Quelle est La durée moyenne des affaires concernant un suspect né à Paris ? Utiliser DATEDIFF(date1, date2) pour avoir la différence entre deux dates. Arrondir à l''unité près.',
'195',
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

INSERT INTO questions (titre, entete, question, reponse, rq, indice, niveau)
VALUES (
'Relaxes de suspects',
'Le juge d''instruction s''interroge sur certains dossiers ayant abouti à une relaxe. Il soupçonne que ces décisions concernent uniquement des affaires où les suspect était agé de plus de 30 ans.',
'Combien y-a-il de rapports concernant des affaires où il y a des verdicts ''Relaxé'' et que tout les suspect ont plus de 30 ans?',
'5',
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
'Dans une affaires, il est possible que tout les suspects n''ont pas plus de 30 ans. Utiliser une sous-requête pour déterminé que tout les suspect étaient agé de plus de 30 ans (principe de négation).',
'DIFFICILE'
);



INSERT INTO questions (titre, entete, question, reponse, rq, indice, niveau)
VALUES (
'Les dossiers brûlants qui s''éternisent',
'Le préfet veux étudier les dossiers qui ont été les plus complexe à résoudre. Il veut connaître, parmi les enquêteurs les plus expérimentés — ceux qui ont fait leurs preuves depuis plus de 5 ans —, les jugements liés aux dossiers de priorité ''HAUTE'' qui ont traîné le plus longtemps avant d''être clôturés.',
'Donner les ''id_jugement'' des ''Couplable'' dans l''ordre croissant, des jugements liés à des affaires de priorité ''HAUTE'' les plus longues des enquêteurs ayant plus de 5ans d''ancienneté.',
'64 79 80 88',
'SELECT id_jugement
     FROM affaires aff, enqueteurs enq, jugements jug
     WHERE aff.responsable = enq.matricule
        AND aff.num_aff = jug.affaire
        AND jug.verdict = ''Coupable''
        AND DATEDIFF(aff.date_cloture, aff.date_ouverture) = (
            SELECT MAX(DATEDIFF(aff2.date_cloture, aff2.date_ouverture))
            FROM affaires aff2, enqueteurs enq2
            WHERE aff2.date_cloture IS NOT NULL
                AND aff2.responsable = enq2.matricule
                AND aff2.priorite = ''HAUTE''
                AND enq2.anciennete > 5
        )
ORDER BY id_jugement;',
'Utiliser ''DATEDIFF'', pemettant d''effecteur la difference entre deux dates. Séparer les numéros par un espace.',
'HARDCORE'
);

COMMIT;