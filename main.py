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
  st.dataframe(df.iloc[::-1], use_container_width=True, hide_index=True)

  with open(ARQUIVO_PONTO, 'rb') as f:
    st.download_button(
        label='📥 Baixar Planilha (CSV)',
        data=f,
        file_name='meu_ponto.csv',
        mime='text/csv',
        use_container_width=True,
    )
