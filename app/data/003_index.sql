-- Créer les index ici n'est pas dérangeant du fait du peu de tuples à insérer (environ 500 répartis entre les tables)

CREATE INDEX idx_enqueteurs_grade ON enqueteurs (grade);
CREATE INDEX idx_enqueteurs_prenom ON enqueteurs (prenom);
CREATE INDEX idx_enqueteurs_telephone ON enqueteurs (telephone);

CREATE INDEX idx_affaires_date_cloture ON affaires (date_cloture);

CREATE INDEX idx_suspects_age ON suspects (age);
CREATE INDEX idx_suspects_prenom ON suspects (prenom);
CREATE INDEX idx_suspects_sexe ON suspects (sexe);

CREATE INDEX idx_rapports_titre ON rapports (titre);
