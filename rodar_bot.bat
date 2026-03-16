@echo off
chcp 65001 > nul
cls

echo.
echo ========================================
echo  Bot Vedanta/Ashram - Windows
echo ========================================
echo.

REM Instalar dependências com versão compatível
echo Instalando dependências...
pip install --upgrade pip
pip install python-telegram-bot==20.7
pip install python-dotenv==1.0.0
pip install requests==2.31.0
pip install google-auth==2.25.2
pip install google-auth-oauthlib==1.2.0
pip install google-auth-httplib2==0.2.0
pip install google-api-python-client==2.107.0
pip install openai==1.3.9
pip install aiohttp==3.13.3 --only-binary :all:

echo.
echo ========================================
echo  Iniciando Bot...
echo ========================================
echo.

python bot_with_groups.py

pause
