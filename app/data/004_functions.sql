DELIMITER //

CREATE OR REPLACE FUNCTION fscore_order(p_nom VARCHAR(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci)
RETURNS INT
READS SQL DATA
BEGIN

    DECLARE niv VARCHAR(20);
    DECLARE fpoint INT;
    DECLARE fscore INT DEFAULT 0;
    DECLARE fin INT DEFAULT 0;
    DECLARE q_rep_ok CURSOR FOR
        SELECT
            niveau
        FROM
            reponses
            INNER JOIN
                questions ON reponses.num = questions.num
        WHERE
            reponses.nom = p_nom
            and reponses.reussit = 1;
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET fin = 1;

    OPEN q_rep_ok;
    boucle: LOOP
        FETCH q_rep_ok INTO niv;

            SET fpoint = CASE niv
                WHEN 'FACILE'    THEN 1
                WHEN 'MOYEN'     THEN 100
                WHEN 'DIFFICILE' THEN 100000
                WHEN 'HARDCORE'  THEN 10000000
                ELSE 0
            END;

            SET fscore := fscore + fpoint;

        IF fin = 1 THEN
            LEAVE boucle;
        END IF;
    END LOOP ;
    CLOSE q_rep_ok;

    RETURN fscore;

END //


DELIMITER ;