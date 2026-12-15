# Checklist operacional | laboratório

Ficha fictícia de conferência com frontend HTML e API Python. A API aceita somente os campos e estados previstos e retorna pendências para revisão humana. Não há banco ou perfis de acesso porque a avaliação não guarda registros. O servidor atende apenas no loopback.

```sh
python3 checklist.py
python3 -m unittest -v
node --check app.js
```

Abra [localhost:8080](http://127.0.0.1:8080), altere um estado e selecione **Avaliar**. Use Python 3.12. O exemplo não requer configuração de serviços externos.
