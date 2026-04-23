from enum import Enum

from django.utils.translation import gettext_lazy as _


class SuccessMessage(str, Enum):
    OPERATION_SUCCESSFUL = _("Opération réussie")
    USER_REGISTERED = _("Utilisateur enregistré avec succès. Un code OTP a été envoyé.")
    OTP_SENT = _("Un nouveau code OTP a été envoyé à votre numéro de téléphone.")
    OTP_VERIFIED = _("Code vérifié avec succès.")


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
            self.VALIDATION_ERROR: _("Erreur de validation des données."),
            self.PHONE_ALREADY_EXISTS: _("Ce numéro de téléphone est déjà enregistré."),
            self.USER_NOT_FOUND: _("Aucun utilisateur trouvé avec ces informations."),
            self.INVALID_OTP: _("Le code OTP fourni est invalide ou déjà utilisé."),
            self.EXPIRED_OTP: _("Ce code OTP a expiré."),
            self.MISSING_API_KEY: _("Clé API manquante dans les headers."),
            self.INVALID_API_KEY: _("Clé API invalide ou non autorisée."),
            self.MISSING_APP_ORIGIN: _("Origine de l'application (X-App-Origin) manquante."),
            self.AUTHENTICATION_FAILED: _("Échec de l'authentification."),
            self.NOT_FOUND: _("La ressource demandée est introuvable."),
            self.METHOD_NOT_ALLOWED: _("La méthode n'est pas autorisée."),
            self.INTERNAL_SERVER_ERROR: _("Une erreur interne du serveur est survenue."),
            self.PERMISSION_DENIED: _("Vous n'avez pas la permission d'effectuer cette action."),
            self.THROTTLED: _("Trop de requêtes, veuillez réessayer plus tard."),
        }
        return messages.get(self, _("Une erreur s'est produite."))
