from enum import Enum


class SuccessMessage(str, Enum):
    OPERATION_SUCCESSFUL = "Opération réussie"
    USER_REGISTERED = "Utilisateur enregistré avec succès. Un code OTP a été envoyé."
    OTP_SENT = "Un nouveau code OTP a été envoyé à votre numéro de téléphone."
    OTP_VERIFIED = "Code vérifié avec succès."


class ErrorCode(str, Enum):
    # Authentication & Registration
    VALIDATION_ERROR = "VALIDATION_ERROR"
    PHONE_ALREADY_EXISTS = "PHONE_ALREADY_EXISTS"
    USER_NOT_FOUND = "USER_NOT_FOUND"
    INVALID_OTP = "INVALID_OTP"
    EXPIRED_OTP = "EXPIRED_OTP"
    
    # Security & API Protection
    MISSING_API_KEY = "MISSING_API_KEY"
    INVALID_API_KEY = "INVALID_API_KEY"
    MISSING_APP_ORIGIN = "MISSING_APP_ORIGIN"
    
    # Generic Errors
    AUTHENTICATION_FAILED = "AUTHENTICATION_FAILED"
    NOT_FOUND = "NOT_FOUND"
    METHOD_NOT_ALLOWED = "METHOD_NOT_ALLOWED"
    INTERNAL_SERVER_ERROR = "INTERNAL_SERVER_ERROR"
    PERMISSION_DENIED = "PERMISSION_DENIED"
    THROTTLED = "THROTTLED"

    @property
    def default_message(self):
        messages = {
            self.VALIDATION_ERROR: "Erreur de validation des données.",
            self.PHONE_ALREADY_EXISTS: "Ce numéro de téléphone est déjà enregistré.",
            self.USER_NOT_FOUND: "Aucun utilisateur trouvé avec ces informations.",
            self.INVALID_OTP: "Le code OTP fourni est invalide ou déjà utilisé.",
            self.EXPIRED_OTP: "Ce code OTP a expiré.",
            self.MISSING_API_KEY: "Clé API manquante dans les headers.",
            self.INVALID_API_KEY: "Clé API invalide ou non autorisée.",
            self.MISSING_APP_ORIGIN: "Origine de l'application (X-App-Origin) manquante.",
            self.AUTHENTICATION_FAILED: "Échec de l'authentification.",
            self.NOT_FOUND: "La ressource demandée est introuvable.",
            self.METHOD_NOT_ALLOWED: "La méthode n'est pas autorisée.",
            self.INTERNAL_SERVER_ERROR: "Une erreur interne du serveur est survenue.",
            self.PERMISSION_DENIED: "Vous n'avez pas la permission d'effectuer cette action.",
            self.THROTTLED: "Trop de requêtes, veuillez réessayer plus tard."
        }
        return messages.get(self, "Une erreur s'est produite.")
