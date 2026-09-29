DELIMITER //

CREATE OR REPLACE PROCEDURE questions_err_suppl(
    IN p_nom VARCHAR(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci,
    IN p_num SMALLINT,
    OUT res BOOLEAN)
BEGIN
    DECLARE err TINYINT;

    SELECT reponses.nb_err
    INTO err
    FROM reponses
    WHERE nom = p_nom
        and num = p_num
    FOR UPDATE;

    IF err < 3 THEN
        UPDATE reponses SET nb_err = err +1
        WHERE nom = p_nom
            and num = p_num;
        SET res := 1;
    ELSE
        SET res := 0;
    END IF;

END//

DELIMITER ;