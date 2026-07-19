# Image du bac a sable : environnement d'execution des scripts et notebooks utilisateur.
#
# Strategie de dependances : on preinstalle une pile scientifique/ML courante afin
# que la majorite des scripts s'executent sans acces reseau ni installation. Pour des
# besoins specifiques, l'utilisateur joint un requirements.txt (installe si
# SANDBOX_PIP_INSTALL=true) ou l'administrateur change SANDBOX_IMAGE (ex: image CUDA
# + PyTorch sur le Jetson Thor).
#
# nbconvert est inclus pour executer les notebooks .ipynb (conversion en script + run).
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

<<<<<<< HEAD
# Pile scientifique de base + visualisation + support des notebooks.
=======
# Pile scientifique de base + support des notebooks.
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
RUN pip install --no-cache-dir \
    numpy \
    pandas \
    scipy \
    scikit-learn \
    matplotlib \
<<<<<<< HEAD
    seaborn \
=======
>>>>>>> 17b8227d94b4b57a0d88aee5551e52dc6f3da33a
    requests \
    nbconvert \
    ipython

# Utilisateur non-root + repertoire de travail lui appartenant.
# Le worker injecte les fichiers du job dans /work et execute en uid 1000.
RUN useradd --uid 1000 --create-home sandbox \
    && mkdir -p /work \
    && chown 1000:1000 /work

WORKDIR /work
USER 1000

# Commande par defaut (remplacee par le worker : "python <entrypoint>" ou notebook).
CMD ["python", "--version"]
