import os
import re
import json
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.linear_model import LogisticRegression

class TextModerator:
    def __init__(self, dataset_path="data/dataset.json", model_path="data/model.joblib"):
        self.dataset_path = dataset_path
        self.model_path = model_path
        self.pipeline = None
        self.load_or_train()

    def _clean_text(self, text: str) -> str:
        text = text.lower()
        leet_map = {'3': 'e', '4': 'a', '@': 'a', '1': 'i', '!': 'i', '0': 'o', '5': 's', '$': 's', '7': 't', '8': 'b'}
        for char, replacement in leet_map.items():
            text = text.replace(char, replacement)

        text = re.sub(r'([a-z])[\.\-\_\*\,\/]+([a-z])', r'\1\2', text)
        text = re.sub(r'(?<=\b[a-z])\s+(?=[a-z]\b)', '', text)
        text = re.sub(r'(.)\1{2,}', r'\1\1', text)
        return text.strip()

    def _check_hard_rules(self, text: str) -> dict | None:
        """Détecte le SPAM évident via Regex avant d'interroger le modèle ML."""
        # 1. Détection de liens / URLs
        url_regex = r'(https?://\S+|www\.\S+|\b[a-z0-9]+\.(com|net|org|gg|bit|ly)\b)'
        if re.search(url_regex, text, re.IGNORECASE):
            return {
                "action": "BAN_DIRECT",
                "predicted_class": 3,
                "confidence": 1.0,
                "reason": "SPAM : Lien non autorisé détecté"
            }

        # 2. Détection de répétitions de caractères excessives (ex: aaaaaaaaaaaaaaa)
        if re.search(r'(.)\1{12,}', text):
            return {
                "action": "WARNING",
                "predicted_class": 3,
                "confidence": 1.0,
                "reason": "SPAM : Répétition excessive de caractères"
            }

        return None

    def _load_dataset(self) -> tuple[list[str], list[int]]:
        if not os.path.exists(self.dataset_path):
            raise FileNotFoundError(f"Dataset introuvable : {self.dataset_path}")

        with open(self.dataset_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        texts, labels = [], []
        # On entraîne le ML sur les 3 classes principales
        for category, label_id in [("clean", 0), ("warning", 1), ("ban", 2)]:
            for item in data.get(category, []):
                texts.append(self._clean_text(item))
                labels.append(label_id)

        return texts, labels

    def train_and_save(self):
        print("🔄 Entraînement du modèle ML (4 classes)...")
        texts, labels = self._load_dataset()

        # On privilégie les mots complets (ngram_range=(1,2)) 
        # et on restreint les caractères aux sous-mots plus longs (4 à 6 lettres)
        union = FeatureUnion([
            # Mots simples et paires de mots
            ('word_tfidf', TfidfVectorizer(ngram_range=(1, 2), min_df=1)),
            # On augmente la taille minimale des fragments de caractères à 4-6
            ('char_tfidf', TfidfVectorizer(analyzer='char_wb', ngram_range=(4, 6)))
        ])

        self.pipeline = Pipeline([
            ('features', union),
            # C=0.6 réduit la réactivité excessive du modèle sur les petits détails
            ('clf', LogisticRegression(C=0.6, max_iter=1000))
        ])

        self.pipeline.fit(texts, labels)
        joblib.dump(self.pipeline, self.model_path)
        print(f"💾 Modèle ML à 4 classes sauvegardé dans '{self.model_path}' !")

    def load_or_train(self):
        if os.path.exists(self.model_path):
            try:
                self.pipeline = joblib.load(self.model_path)
            except Exception:
                self.train_and_save()
        else:
            self.train_and_save()

    def analyze(self, text: str) -> dict:
        cleaned = self._clean_text(text)
        
        # 1. Règles Regex strictes (Liens / URLs / Spams évidents)
        spam_check = self._check_hard_rules(text)
        if spam_check:
            spam_check.update({"text": text, "cleaned_text": cleaned})
            return spam_check

        # 2. PRÉDICTION DIRECTE DU MODÈLE ML (Sans seuil de repli)
        predicted_class = int(self.pipeline.predict([cleaned])[0])
        probabilities = self.pipeline.predict_proba([cleaned])[0]

        classes_map = {
            0: ("ALLOW", "Message conforme"),
            1: ("WARNING", "Avertissement : Comportement limite"),
            2: ("BAN_DIRECT", "BAN DIRECT : Insulte grave ou propos haineux"),
            3: ("SPAM", "SPAM : Message indésirable ou répétitif")
        }

        action, reason = classes_map.get(predicted_class, ("ALLOW", "Message conforme"))

        return {
            "text": text,
            "cleaned_text": cleaned,
            "predicted_class": predicted_class,
            "action": action,
            "confidence": round(float(max(probabilities)), 4),
            "reason": reason
        }

if __name__ == "__main__":
    mod = TextModerator()
    mod.train_and_save()