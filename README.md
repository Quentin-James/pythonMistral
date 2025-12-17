# Schema Service - API Python pour génération de schémas avec IA

API FastAPI qui utilise Mistral AI pour générer des schémas architecturaux et les exporter en PDF avec mise en forme professionnelle.

## Fonctionnalités

- ✨ Génération de schémas via Mistral AI
- 📄 Export PDF avec mise en forme riche :
  - Titres en **rouge**
  - Sous-titres en *italique*
  - Liens cliquables en bleu
  - Code syntax highlighting
  - Support Markdown
- 🚀 Interface Swagger interactive
- 🔄 API REST simple

## Installation

```powershell
# Activer l'environnement virtuel
.\.venv\Scripts\Activate.ps1

# Installer les dépendances
pip install -r requirements.txt

# Créer le fichier .env avec votre clé Mistral
Set-Content -Path .env -Value "MISTRAL_API_KEY=votre_clé_ici"
```

## Lancement

```powershell
# Lancer le serveur (ouvre automatiquement Swagger)
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Par défaut, l'interface Swagger s'ouvre automatiquement à http://127.0.0.1:8000/swagger

## Configuration

Variables d'environnement (fichier `.env`) :

```env
MISTRAL_API_KEY=votre_clé_mistral
OPEN_SWAGGER_ON_START=1           # 1=ouvre Swagger automatiquement, 0=non
SWAGGER_URL=http://127.0.0.1:8000/swagger
```

## Endpoints

### GET /schema
Génère un schéma en format texte (JSON)

**Paramètres:**
- `prompt` (query, optionnel): Le prompt à envoyer à l'IA

**Exemple:**
```powershell
curl "http://127.0.0.1:8000/schema?prompt=architecture%20SOLID%20Angular"
```

**Réponse:**
```json
{
  "ok": true,
  "schema": "Voici un schéma d'architecture SOLID..."
}
```

### GET /schema/pdf
Génère un schéma et le retourne en PDF avec mise en forme

**Paramètres:**
- `prompt` (query, optionnel): Le prompt à envoyer à l'IA

**Exemple:**
```powershell
curl -o schema.pdf "http://127.0.0.1:8000/schema/pdf?prompt=architecture%20SOLID%20Angular"
```

## Mise en forme PDF

Le PDF généré inclut automatiquement :

- **Titres (#)** : Rouge, police Helvetica-Bold 16pt
- **Sous-titres (##, ###)** : Gris, italique 14pt
- **Texte normal** : Noir, Helvetica 10pt
- **Code** : Bleu, Courier 9pt avec indentation
- **Liens [text](url)** : Bleu souligné, cliquables
- **Gras \*\*text\*\*** : Rendu en gras
- **Italique \*text\*** : Rendu en italique
- **Puces (- ou \*)** : Transformées en tirets simples (pas de carrés noirs ✅)

### Caractères Unicode nettoyés automatiquement

Pour éviter les carrés noirs (■) dans le PDF, tous les caractères Unicode spéciaux sont automatiquement convertis en équivalents ASCII :
- Puces décoratives (•, ‣, ◦) → tiret simple (-)
- Tirets spéciaux (–, —) → tiret ASCII (-)
- Guillemets typographiques (' ' " ") → guillemets ASCII (' ")
- Symboles box-drawing (├ │ └ ─) → | et -

## Test

Pour tester l'extraction et la génération PDF :

```powershell
python test_extraction_complete.py
```

## Structure du projet

```
Micro-serviceIA/
├── main.py                        # API FastAPI avec endpoints
├── Shemas.py                      # Logique d'appel à Mistral AI
├── response.py                    # Utilitaires extraction et génération PDF
├── PromptIdee.py                  # (optionnel) Prompts prédéfinis
├── PromptStack.py                 # (optionnel) Gestion de stack de prompts
├── requirements.txt               # Dépendances Python
├── .env                           # Configuration (à créer)
├── test_extraction_complete.py   # Tests
├── test_extract.py                # Tests unitaires extraction
└── README.md                      # Cette documentation
```

## Exemple d'architecture Angular SOLID pour paris sportifs

Voici un exemple de structure générée par l'API pour une application Angular de paris sportifs suivant les principes SOLID :

```
app/
│
├── core/                          # Module central (singleton, services globaux)
│   ├── auth/                      # Gestion de l'authentification
│   ├── guards/                    # Gardes de routes (ex: AuthGuard)
│   ├── interceptors/              # Intercepteurs HTTP (ex: JWT)
│   └── services/                  # Services partagés (ex: ApiService, Logger)
│
├── shared/                        # Module partagé (composants/pipes/directives réutilisables)
│   ├── components/                # Boutons, modales, etc.
│   ├── pipes/                     # Pipes (ex: formatOdds.pipe.ts)
│   ├── directives/                # Directives custom
│   └── models/                    # Interfaces/DTOs partagés
│
├── features/                      # Modules fonctionnels
│   ├── bets/                      # Gestion des paris
│   │   ├── components/
│   │   ├── services/
│   │   └── models/
│   │
│   ├── events/                    # Événements sportifs
│   │   ├── components/
│   │   ├── services/
│   │   └── models/
│   │
│   ├── wallet/                    # Portefeuille/solde
│   │   ├── components/
│   │   ├── services/
│   │   └── models/
│   │
│   └── profile/                   # Profil utilisateur
│       ├── components/
│       ├── services/
│       └── models/
│
├── app-routing.module.ts
├── app.component.ts
└── app.module.ts
```

### Principes SOLID appliqués

- **S (Single Responsibility)** : Chaque service/composant a une seule responsabilité
- **O (Open/Closed)** : Extensions via injection de dépendances, pas de modifications
- **L (Liskov Substitution)** : Les implémentations respectent leurs interfaces
- **I (Interface Segregation)** : Interfaces spécifiques (IBetRepository, IAuthService)
- **D (Dependency Inversion)** : Composants dépendent d'abstractions (services injectés)

## Intégration C#

Exemple d'appel depuis C# :

```csharp
using System;
using System.IO;
using System.Net.Http;
using System.Threading.Tasks;

class Program
{
    static async Task Main()
    {
        var prompt = Uri.EscapeDataString("architecture SOLID Angular");
        var url = $"http://127.0.0.1:8000/schema/pdf?prompt={prompt}";
        
        using var http = new HttpClient();
        using var res = await http.GetAsync(url);
        res.EnsureSuccessStatusCode();
        
        var bytes = await res.Content.ReadAsByteArrayAsync();
        File.WriteAllBytes("schema.pdf", bytes);
        
        Console.WriteLine($"PDF généré: {bytes.Length} octets");
    }
}
```

## Troubleshooting

### Réponse tronquée "Voici un schéma d\"

**Cause:** Extraction incomplète du contenu SDK  
**Solution:** Vérifiez que vous utilisez la dernière version de `Shemas.py` qui accède directement à `res.choices[0].message.content`

### Caractères ' n ' dans le PDF

**Cause:** Échappements non convertis  
**Solution:** La fonction `_extract_assistant_from_sdk_string` dans `response.py` gère maintenant ces cas

### PDF sans couleurs ou mise en forme

**Cause:** Utilisation de l'ancien `text_to_pdf`  
**Solution:** Assurez-vous d'utiliser la version avec Platypus (reportlab) qui supporte les styles

## Dépendances

- fastapi
- uvicorn[standard]
- reportlab
- python-dotenv
- mistralai

## Licence

MIT

