import csv
from datetime import datetime
import os
import pandas as pd
import streamlit as st

ARQUIVO_PONTO = 'registros_ponto.csv'

st.set_page_config(page_title='Meu Ponto', page_icon='⏰')


def inicializar_arquivo():
  if not os.path.exists(ARQUIVO_PONTO):
    with open(ARQUIVO_PONTO, mode='w', newline='', encoding='utf-8') as arquivo:
      escritor = csv.writer(arquivo, delimiter=';')
      escritor.writerow(['Data', 'Hora', 'Tipo', 'Observacao'])


def registrar_ponto(tipo, obs):
  agora = datetime.now()
  data_atual = agora.strftime('%d/%m/%Y')
  hora_atual = agora.strftime('%H:%M:%S')

  if not obs.strip():
    obs = 'Sem observação'

  with open(ARQUIVO_PONTO, mode='a', newline='', encoding='utf-8') as arquivo:
    escritor = csv.writer(arquivo, delimiter=';')
    escritor.writerow([data_atual, hora_atual, tipo, obs])

  st.success(f'✅ {tipo} registrada às {hora_atual}!')


inicializar_arquivo()

st.title('⏰ Registro de Ponto')

observacao = st.text_input(
    'Observação (opcional):', placeholder='Ex: Home office, consulta...'
)

col1, col2 = st.columns(2)
with col1:
  if st.button('🟢 ENTRADA', use_container_width=True):
    registrar_ponto('Entrada', observacao)

with col2:
  if st.button('🔴 SAÍDA', use_container_width=True):
    registrar_ponto('Saída', observacao)

st.divider()

st.subheader('📋 Histórico')
if os.path.exists(ARQUIVO_PONTO):
  df = pd.read_csv(ARQUIVO_PONTO, delimiter=';')

  if not df.empty:
    # Mostra os mais recentes primeiro
    st.dataframe(df.iloc[::-1], use_container_width=True, hide_index=True)

    # --- NOVA FUNÇÃO: EXCLUIR REGISTRO ---
    with st.expander('🗑️ Excluir um registro'):
      # Cria uma lista legível com Data, Hora e Tipo para escolher no telemóvel
      opcoes = [
          f"{i} | {row['Data']} às {row['Hora']} ({row['Tipo']})"
          for i, row in df.iterrows()
      ]
      # Inverte para mostrar os mais recentes no topo da lista
      opcoes_invertidas = opcoes[::-1]

      escolha = st.selectbox('Selecione o registro:', opcoes_invertidas)

      if st.button('Confirmar Exclusão', type='primary'):
        # Pega o índice original da linha antes do "|"
        indice_para_apagar = int(escolha.split(' | ')[0])
        df = df.drop(indice_para_apagar)
        df.to_csv(ARQUIVO_PONTO, sep=';', index=False, encoding='utf-8')
        st.rerun()  # Atualiza a tela imediatamente

    # Botão para baixar a planilha
    with open(ARQUIVO_PONTO, 'rb') as f:
      st.download_button(
          label='📥 Baixar Planilha (CSV)',
          data=f,
          file_name='meu_ponto.csv',
          mime='text/csv',
          use_container_width=True,
      )
  else:
    st.info('Ainda não existem registros salvos.')
