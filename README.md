# SignApp 1.0

Créer des clés, signer des fichiers et garder ses phrases de passe dans un coffre chiffré.

## Ubuntu 24.04 ou plus récent

    sudo apt install ./signapp_1.0_all.deb

## Windows

Dans PowerShell :

    winget install --id Python.Python.3.14 -e
    winget install --id Git.Git -e

Rouvrez PowerShell, puis :

    py -m pip install cryptography

Ouvrez ensuite `signapp.pyw` par un double-clic.

## Vérifier une signature

    openssl dgst -sha256 -verify cle-publique.pem -signature fichier.sig fichier

## Sécurité

Ne publiez jamais `cle-privee.pem`, `signapp_coffre.json` ni vos phrases de passe.

## Contact et licence

Philippe LEVEQUE. Questions et problèmes : https://github.com/Philippe-LEV/SignApp/issues
Dépôt : https://github.com/Philippe-LEV/SignApp
Licence MIT (fichier LICENSE). Réalisé avec l'aide de Claude AI.
