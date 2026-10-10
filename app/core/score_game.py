from sqlalchemy import Engine, text


def ensure_puzzle_initialized(conn, player_id, question_num):
    """Vérifie que (nom, num) existe et l'initialise si ce n'est pas le cas."""
    check_query = text("SELECT nom FROM reponses WHERE nom = :nom AND num = :num")
    res = conn.execute(check_query, {"nom": player_id, "num": question_num}).first()

    if not res:
        insert_query = text("INSERT INTO reponses(nom, num) VALUES (:nom, :num)")
        conn.execute(insert_query, {"nom": player_id, "num": question_num})
    
def load_game_data_from_db(engine: Engine):
    """Charge l'état global du jeu sous la forme d'un dictionnaire."""
    query = text("""
        SELECT 
            g.nom AS player_id,
            r.num AS question_num,
            COALESCE(r.reussit, 0) AS solved,
            COALESCE(r.nb_err, 0) AS errors_count,
            COALESCE(r.pt_gain, 0) AS points_awarded,
            COALESCE(r.indice_utl, 0) AS hint_used,
            LOWER(q.niveau) AS difficulty,
            g.type AS player_type
        FROM groupes g
        LEFT JOIN reponses r ON g.nom = r.nom
        LEFT JOIN questions q ON r.num = q.num
        WHERE g.type = 'PARTICIPANT'
        ORDER BY g.nom, r.num;
    """)

    players = {}

    with engine.connect() as conn:
        result = conn.execute(query)
        for row in result:
            player_id = row.player_id
            puzzle_id = f"question_{row.question_num}"

            if player_id not in players:
                players[player_id] = {
                    "total_score": 0,
                    "hardcore_resolved": False,
                    "type": row.player_type,
                    "puzzles": {},
                }

            is_solved = bool(row.solved)
            difficulty = row.difficulty or ""

            players[player_id]["puzzles"][puzzle_id] = {
                "difficulty": difficulty,
                "solved": is_solved,
                "errors_count": row.errors_count,
                "points_awarded": row.points_awarded,
                "hint_used": bool(row.hint_used),
            }

            if is_solved and difficulty == "hardcore":
                players[player_id]["hardcore_resolved"] = True

        scores_query = text("SELECT nom, total_point FROM vw_gr_classement")
        ranked_players = {}
        for row in conn.execute(scores_query):
            if row.nom in players:
                players[row.nom]["total_score"] = row.total_point or 0
                ranked_players[row.nom] = players[row.nom]

        ranked_players.update(
            (player_id, players[player_id])
            for player_id, players[player_id] in players.items()
            if player_id not in ranked_players
        )
        players = ranked_players

    return {"players": players}

def record_puzzle_submission(
    engine,
    player_id,
    puzzle_id,
    is_solved,
):
    """Enregistre le résultat soumis par le joueur."""
    question_num = int(puzzle_id.replace("question_", ""))

    with engine.begin() as conn:
        ensure_puzzle_initialized(conn, player_id, question_num)

        if is_solved:
            update_query = text("""
                UPDATE reponses 
                SET reussit = 1
                WHERE nom = :nom AND num = :num
            """)
            conn.execute(update_query, {
                "nom": player_id,
                "num": question_num,
            })
        else:
            conn.execute(
                text("CALL questions_err_suppl(:nom, :num, @resu)"),
                {"nom": player_id, "num": question_num},
            )

    return load_game_data_from_db(engine)

def mark_hint_as_used(engine, player_id, puzzle_id):
    """Débloque l'indice sur demande de l'utilisateur et met à jour la base en conséquence."""
    question_num = int(puzzle_id.replace("question_", ""))

    with engine.begin() as conn:
        ensure_puzzle_initialized(conn, player_id, question_num)
        conn.execute(
            text("UPDATE reponses SET indice_utl = 1 WHERE nom = :nom AND num = :num"),
            {"nom": player_id, "num": question_num},
        )

    return load_game_data_from_db(engine)

def add_player_bonus(engine : Engine, player_id, points) -> int:
    """Ajoute des points bonus à un groupe."""
    query = text("""
        UPDATE groupes 
        SET bonus = bonus + :pts 
        WHERE nom = :nom
    """)
    select_query = text("SELECT bonus FROM groupes WHERE nom = :nom")

    with engine.begin() as conn:
        conn.execute(query, {"pts": points, "nom": player_id})
        new_bonus = conn.execute(select_query, {"nom": player_id}).scalar()

    return new_bonus

def remove_player_bonus(engine : Engine, player_id, points) -> int:
    """Retire des points bonus à un groupe."""
    query = text("""
        UPDATE groupes 
        SET bonus = bonus - :pts 
        WHERE nom = :nom
    """)

    select_query = text("SELECT bonus FROM groupes WHERE nom = :nom")

    with engine.begin() as conn:
        conn.execute(query, {"pts": points, "nom": player_id})
        new_bonus = conn.execute(select_query, {"nom": player_id}).scalar()

    return new_bonus

def account_is_desactivated(engine : Engine, player_id):
    query = text("SELECT 1 FROM groupes WHERE nom = :name AND statut = 'INACTIF';")

    with engine.begin() as conn:
        account = conn.execute(query, {"name" : player_id}).scalar()

    return bool(account)
