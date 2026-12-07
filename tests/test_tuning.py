import pytest

from mlops_projet.models.pipeline import MODELES, build_pipeline
from mlops_projet.models.tuning import GRILLES, rechercher


@pytest.mark.parametrize("model", MODELES)
def test_parametres_grille(model):
    pipeline = build_pipeline(model)

    params = {
        nom: valeurs[0]
        for nom, valeurs in GRILLES[model].items()
    }

    pipeline.set_params(**params)


def test_rechercher(jeu):
    X, y = jeu

    resultat = rechercher("logreg", "standard", X, y)

    assert resultat.best_params_["modele__C"] in GRILLES["logreg"]["modele__C"]
