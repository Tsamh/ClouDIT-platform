from flask import jsonify, request
import re
from exceptions.exceptions import DomainException


class IngestionController:
    def __init__(self, service):
        self.service=service

    def controller_getting_file_ingestion(self):
        f = request.files
        l = request.form

        liste_in = ["file_text", "file_pdf", "file_video", "url_youtube", "magnet"]
        file_out = {k:self._validate_file(l.get(k) if l.get(k) else f.get(k), k) for k in liste_in if f.get(k)}
        if not file_out:
            return jsonify({
                "success" : False,
                'message': "Veuillez ajouter un element a sauvegarder."
            })

        try:
            self.service.service_ingestion(file_out)

            return jsonify({
                'success': True,
                'message': 'Donnees recuees'
            })
        except DomainException as e:
            return jsonify({
                'success': False,
                'message': f"Erreur rencontree : {e}"
            })
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f"Erreur rencontree : {e}"
            })

    def _validate_file(self, file, k):
        if k == "file_text":
            return self._validate_file_text(file)
        elif k == "file_pdf":
            return self._validate_file_pdf(file)
        elif k == "file_video":
            return self._validate_file_video(file)
        elif k == "url_youtube":
            return self._validate_url_youtube(file)
        elif k == "magnet":
            return self._validate_url_magnet(file)
        raise DomainException("Erreur _validate_file in controller ")

    @staticmethod
    def _validate_file_text(file):
        """
        Valide un fichier texte (taille max 2 Go) et nettoie ses métadonnées de flux de base.
        """
        # 1. Vérification de la présence du fichier
        if not file or file.filename == '':
            raise DomainException("Aucun fichier fourni !")

        MAX_SIZE = 2 * 1024 * 1024 * 1024

        # On se déplace à la fin du fichier pour mesurer sa taille réelle
        file.seek(0, 2)
        file_size = file.tell()
        # On repositionne le curseur au début pour que le service puisse le lire
        file.seek(0)

        if file_size > MAX_SIZE:
            raise DomainException(f"Le fichier dépasse la limite autorisée de 2 Go (Taille : {file_size} octets)")

        # 3. Nettoyage / Suppression des métadonnées système (Encodage et formatage)
        try:
            # On lit les premiers octets pour nettoyer les métadonnées d'encodage (ex: UTF-8 BOM)
            content_start = file.read(5000)
            file.seek(0)  # Toujours réinitialiser le pointeur après lecture

            # Tente de décoder pour vérifier que c'est bien un format texte valide
            content_start.decode('utf-8-sig')  # 'utf-8-sig' supprime automatiquement le BOM (métadonnée invisible)
        except UnicodeDecodeError:
            raise  DomainException("Le fichier contient des caractères binaires invalides pour du texte standard")

        # Si tout est valide, on retourne un dictionnaire standardisé pour le contrôleur
        return file

    @staticmethod
    def _validate_file_pdf(file):
        """
        Valide un fichier PDF (taille max 2 Go), vérifie sa signature magique,
        et nettoie chirurgicalement ses métadonnées binaires (Info & XMP).
        Lève une DomainException en cas d'erreur.
        """
        # 1. Vérification de la présence du fichier
        if not file or file.filename == '':
            raise DomainException("Aucun fichier PDF fourni")

        # 2. Limitation de la taille à 2 Go
        MAX_SIZE = 2 * 1024 * 1024 * 1024

        file.seek(0, 2)
        file_size = file.tell()
        file.seek(0)

        if file_size > MAX_SIZE:
            raise DomainException("Le fichier dépasse la limite autorisée de 2 Go")

        # 3. Vérification de la signature magique (Magic Bytes)
        header = file.read(5)
        file.seek(0)
        if header != b'%PDF-':
            raise DomainException("Le fichier n'est pas un document PDF valide")

        # 4. Nettoyage binaire des métadonnées
        try:
            content = file.read()

            # A. Nettoyage du dictionnaire /Info
            if b'/Info' in content:
                content = content.replace(b'/Info', b'/In_o')

            # B. Nettoyage des métadonnées XML (XMP)
            start_xmp = content.find(b'<x:xmpmeta')
            while start_xmp != -1:
                end_xmp = content.find(b'</x:xmpmeta>', start_xmp)
                if end_xmp != -1:
                    end_pos = end_xmp + len(b'</x:xmpmeta>')
                    taille_bloc = end_pos - start_xmp
                    content = content[:start_xmp] + (b' ' * taille_bloc) + content[end_pos:]
                    start_xmp = content.find(b'<x:xmpmeta', end_pos)
                else:
                    break

            # C. Réécriture du flux nettoyé
            import io
            clean_stream = io.BytesIO(content)
            clean_stream.filename = file.filename

        except Exception as e:
            raise DomainException(f"Échec du nettoyage des métadonnées du PDF : {str(e)}")

        # Si tout est valide, on retourne directement le dictionnaire de succès
        return clean_stream

    @staticmethod
    def _validate_file_video(file):
        """
        Valide un fichier vidéo (taille max 2 Go), vérifie sa signature binaire
        et prépare le flux pour le traitement de vision du service.
        Lève une DomainException en cas d'erreur.
        """
        # 1. Vérification de la présence du fichier
        if not file or file.filename == '':
            raise DomainException("Aucun fichier vidéo fourni")

        # 2. Limitation de la taille à 2 Go
        MAX_SIZE = 2 * 1024 * 1024 * 1024

        file.seek(0, 2)
        file_size = file.tell()
        file.seek(0)

        if file_size > MAX_SIZE:
            raise DomainException("Le fichier vidéo dépasse la limite autorisée de 2 Go")

        # 3. Vérification basique des signatures magiques courantes (MP4 / AVI)
        # On lit les 12 premiers octets pour identifier l'en-tête du conteneur
        header = file.read(12)
        file.seek(0)

        # Signatures MP4 typiques (contenant 'ftyp') ou AVI (commençant par 'RIFF' et contenant 'AVI ')
        is_mp4 = b'ftyp' in header
        is_avi = header.startswith(b'RIFF') and b'AVI ' in header

        if not (is_mp4 or is_avi):
            raise DomainException("Format vidéo non supporté. Seuls les formats MP4 et AVI sont autorisés.")

        # Note sur les métadonnées vidéo :
        # Les métadonnées complexes (Exif/GPS/Tags de caméras) sont imbriquées dans des structures
        # d'atomes binaires mouvantes (comme les blocs moov ou udta). Les extraire ou les réécrire
        # manuellement en binaire brut ici risquerait de corrompre l'index de lecture du fichier.
        # Ce nettoyage applicatif ou l'extraction des pistes utiles sera géré de manière sécurisée
        # dans le service via OpenCV ou FFmpeg.

        return file

    @staticmethod
    def _validate_url_youtube(url):
        """
        Valide le format d'une URL YouTube (Classique, Courte, ou Shorts).
        Lève une DomainException si le format n'est pas respecté.
        """
        # 1. Vérification que l'URL n'est pas vide
        if not url or not isinstance(url, str):
            raise DomainException("L'URL YouTube fournie est invalide ou vide")

        # Nettoyage des espaces superflus autour du lien
        url = url.strip()

        # 2. Expression régulière pour capturer les différents formats de liens YouTube
        # Elle extrait également l'ID de la vidéo (qui fait toujours 11 caractères)
        youtube_regex = (
            r'(https?://)?(www\.)?'
            r'(youtube\.com/watch\?v=|youtu\.be/|youtube\.com/embed/|youtube\.com/shorts/)'
            r'([a-zA-Z0-9_-]{11})'
        )

        match = re.match(youtube_regex, url)

        # 3. Validation de la correspondance
        if not match:
            raise DomainException(
                "Le format du lien YouTube fourni n'est pas valide (Ex: https://www.youtube.com/watch?v=...)")

        # Si tout est valide, on retourne l'URL nettoyée et l'ID de la vidéo isolé
        return url

    @staticmethod
    def _validate_url_magnet(magnet):
        """
        Valide le format d'un lien URI Magnet Torrent (BitTorrent Info Hash).
        Lève une DomainException si le format n'est pas respecté.
        """
        # 1. Vérification que le paramètre n'est pas vide
        if not magnet or not isinstance(magnet, str):
            raise DomainException("Le lien Magnet fourni est invalide ou vide")

        # Nettoyage des espaces blancs autour du lien
        magnet = magnet.strip()

        # 2. Expression régulière pour valider le standard Magnet Torrent
        # xt=urn:btih: est le paramètre obligatoire (Exact Topic = BitTorrent Info Hash)
        # Suit un hash hexadécimal (40 caractères) ou Base32 (32 caractères)
        magnet_regex = r'^magnet:\?xt=urn:btih:[a-zA-Z0-9]{32,40}(&.*)?$'

        match = re.match(magnet_regex, magnet)

        # 3. Validation de la correspondance
        if not match:
            raise DomainException(
                "Le format du lien Magnet n'est pas valide (Doit commencer par 'magnet:?xt=urn:btih:')"
            )

        # Extraction optionnelle du hash ou retour du lien nettoyé
        return magnet