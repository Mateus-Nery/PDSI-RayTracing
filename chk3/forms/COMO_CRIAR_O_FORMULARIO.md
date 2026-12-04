# Como criar o formulário (para um integrante da equipe)

Leva uns 10 minutos. Quem rodar fica como dono do formulário.

1. **Confira as imagens** `pergunta_1.png` a `pergunta_4.png` (nesta pasta) no celular e no computador. O `gabarito.csv` **não** vai para o formulário nem para a turma.
2. **Suba as quatro imagens** para uma pasta nova no seu Google Drive (por exemplo, `CHK3-formulario`). Copie o id da pasta: é o trecho final do link, depois de `/folders/`.
3. Abra <https://script.google.com>, clique em **Novo projeto** e apague o conteúdo do editor.
4. Cole todo o `criar_formulario.gs` e troque `COLE_AQUI_O_ID_DA_PASTA` pelo id da pasta.
5. Escolha a função **criarFormulario** no menu de cima e clique em **Executar**. Na primeira vez o Google pede autorização (Drive, Forms e acionadores): autorize com a sua conta.
6. Abra **Execuções** (ou o registro, embaixo) e copie o link **Responder**. Abra o link de **Editar** e confira:
   - as quatro imagens aparecem e dá para ampliar;
   - em *Configurações → Respostas*, "Coletar endereços de e-mail" está **desligado**;
   - em *Configurações*, "Restringir a usuários" (se existir, em conta institucional) está **desligado**, para quem não usa a conta da UFG também responder.
7. **Antes de enviar**, a equipe escreve em `chk3/forms/expectativa.md` o que espera que a turma escolha em cada pergunta.
8. Envie o link **Responder** para a turma. A equipe não responde.

O formulário fecha sozinho na **sexta, 04/12, às 8h** (acionador criado pelo script). Depois disso:

- No editor do formulário: **Respostas → ⋮ → Baixar respostas (.csv)**.
- Salve o arquivo como `chk3/forms/respostas.csv` e avise: a análise (fase 3) usa esse arquivo e o gabarito.

**Se a execução falhar na imagem** (o Forms pode recusar imagem grande pelo script): rode mesmo assim apagando as linhas `form.addImageItem()...setImage(imagem);` e depois, no editor, use **Adicionar imagem** antes de cada pergunta e suba o PNG correspondente pela própria interface.
