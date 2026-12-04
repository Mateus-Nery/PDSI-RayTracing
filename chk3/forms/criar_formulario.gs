/**
 * CHK3 · Equipe Turing (PDSI/INF0413) · cria o formulário de percepção visual.
 *
 * Como usar: veja chk3/forms/COMO_CRIAR_O_FORMULARIO.md.
 * Antes de rodar, preencha PASTA_ID com o id da pasta do Google Drive onde estão
 * pergunta_1.png ... pergunta_4.png (o id é o trecho final do link da pasta).
 *
 * O que o script faz:
 *  - cria o formulário com a introdução e as 5 perguntas pedidas;
 *  - não coleta e-mail nem nome;
 *  - agenda o fechamento para sexta, 04/12/2026, às 8h (horário de Brasília);
 *  - escreve no registro (Execuções) o link de edição e o link para responder.
 */

const PASTA_ID = '1ZrFEPsgdHrC3rUf5VOPViRT189RFZsNc';  // pasta CHK3-formulario no Drive
const FECHAMENTO = new Date('2026-12-04T08:00:00-03:00');

const TITULO = 'Pesquisa de percepção visual · PDSI';
const INTRODUCAO =
  'Pesquisa anônima da disciplina de PDSI, leva cerca de 2 minutos. ' +
  'Compare cada imagem com a referência e responda pelo que você enxerga.';
const PERGUNTA = 'Qual imagem (A, B, C ou D) está mais próxima da referência?';
const OPCOES = ['A', 'B', 'C', 'D', 'Não vejo diferença'];

function criarFormulario() {
  if (PASTA_ID === 'COLE_AQUI_O_ID_DA_PASTA') {
    throw new Error('Preencha PASTA_ID com o id da pasta do Drive que tem as imagens.');
  }
  const pasta = DriveApp.getFolderById(PASTA_ID);

  const form = FormApp.create(TITULO);
  form.setDescription(INTRODUCAO);
  form.setCollectEmail(false);
  form.setLimitOneResponsePerUser(false);   // exigir login pediria conta Google
  // Em conta institucional (UFG), o Forms pode restringir as respostas ao domínio.
  // Desliga isso para quem não usa a conta da UFG também responder.
  try { form.setRequireLogin(false); } catch (e) { Logger.log('setRequireLogin: ' + e); }
  form.setAllowResponseEdits(false);
  form.setShowLinkToRespondAgain(false);
  form.setProgressBar(true);
  form.setConfirmationMessage('Obrigado! Sua resposta foi registrada.');

  for (let n = 1; n <= 4; n++) {
    const arquivos = pasta.getFilesByName('pergunta_' + n + '.png');
    if (!arquivos.hasNext()) {
      throw new Error('Não achei pergunta_' + n + '.png na pasta.');
    }
    const imagem = arquivos.next().getBlob();
    form.addPageBreakItem().setTitle('Pergunta ' + n + ' de 4');
    form.addImageItem()
      .setTitle('Imagem ' + n)
      .setHelpText('Toque ou clique na imagem para ampliar. Em cima, a referência; ' +
                   'embaixo de cada imagem, o mesmo trecho ampliado.')
      .setImage(imagem);
    form.addMultipleChoiceItem()
      .setTitle(PERGUNTA)
      .setChoiceValues(OPCOES)
      .setRequired(true);
  }

  form.addPageBreakItem().setTitle('Última pergunta');
  form.addMultipleChoiceItem()
    .setTitle('Você está respondendo em:')
    .setChoiceValues(['celular', 'computador', 'tablet'])
    .setRequired(true);

  // Fechamento automático às 8h de sexta (04/12/2026).
  PropertiesService.getScriptProperties().setProperty('FORM_ID', form.getId());
  ScriptApp.newTrigger('fecharFormulario').timeBased().at(FECHAMENTO).create();

  Logger.log('Editar:    ' + form.getEditUrl());
  Logger.log('Responder: ' + form.getPublishedUrl());
  Logger.log('Fecha em:  ' + FECHAMENTO.toString());
}

function fecharFormulario() {
  const id = PropertiesService.getScriptProperties().getProperty('FORM_ID');
  if (!id) return;
  FormApp.openById(id).setAcceptingResponses(false);
}
