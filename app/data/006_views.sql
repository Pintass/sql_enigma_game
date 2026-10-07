-- Tous les groupes non-superviseur existant par défaut 0 points
-- groupe, point total default 0, hardcore défault false
CREATE OR REPLACE VIEW vw_gr_classement AS (
    SELECT
        nm.nom as nom,
        coalesce(total_point + bonus, total_point, bonus, 0) as total_point
    FROM
        (SELECT
            nom,
            bonus,
            fscore_order(nom) as fscore
        FROM
            groupes
        WHERE
            type = 'PARTICIPANT') nm
        LEFT JOIN
            (SELECT
                nom,
                SUM(pt_gain) as total_point
            FROM
                reponses
            GROUP BY
                nom
            ) pt
        ON nm.nom = pt.nom
    ORDER BY
        pt.total_point DESC,
        nm.fscore DESC,
        nom
);
