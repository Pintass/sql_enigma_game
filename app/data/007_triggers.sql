DELIMITER /
CREATE OR REPLACE TRIGGER calcul_point_aft_reussite
    BEFORE UPDATE ON reponses
    FOR EACH ROW
BEGIN
    DECLARE niv VARCHAR(20);
    DECLARE err TINYINT;
    DECLARE ind TINYINT;
    DECLARE base TINYINT;
    DECLARE penalite TINYINT;

    IF NEW.reussit = 1 THEN

        SELECT niveau
        INTO niv
        FROM questions
        WHERE questions.num = OLD.num;

        SELECT nb_err, indice_utl
        INTO err, ind
        FROM reponses
        WHERE reponses.nom = OLD.nom
            and reponses.num = OLD.num;

        SET base = CASE niv
            WHEN 'FACILE'    THEN 5
            WHEN 'MOYEN'     THEN 10
            WHEN 'DIFFICILE' THEN 15
            WHEN 'HARDCORE'  THEN 20
        END;
        SET penalite = CASE niv
            WHEN 'FACILE'    THEN 1
            WHEN 'MOYEN'     THEN 3
            WHEN 'DIFFICILE' THEN 4
            WHEN 'HARDCORE'  THEN 5
        END;

        SET NEW.pt_gain := IFNULL(base + (penalite * err) - ind, 0);

    END IF;

END /

DELIMITER ;