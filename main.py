from datetime import datetime
import pandas as pd
import streamlit as st
from streamlit_gsheets import GSheetsConnection
import holidays 

st.set_page_config(page_title="Meu Ponto", page_icon="⏰")

conn = st.connection("gsheets", type=GSheetsConnection)


def carregar_dados():
  return conn.read(worksheet="Folha1", ttl=0)


def registrar_ponto(tipo, obs):
  agora = datetime.now()
  feriados_pt = holidays.PT()
  data_atual = agora.strftime("%d/%m/%Y")
  hora_atual = agora.strftime("%H:%M:%S")

  if not obs.strip():
    observacao_final = obs
  elif agora.date() in feriados_pt:
    nome_feriado = feriados_pt.get(agora.date())
    observacao_final = f"Feriado ({nome_feriado})"
  elif agora.weekday() ==6:
    observacao_final = "Domingo"
  else:
    observacao_final = "Dia normal"
    obs = "Sem observação"

  df_atual = carregar_dados()
  nova_linha = pd.DataFrame([{
      "Data": data_atual,
      "Hora": hora_atual,
      "Tipo": tipo,
      "Observacao": obs,
  }])
  df_atualizado = pd.concat([df_atual, nova_linha], ignore_index=True)

  conn.update(worksheet="Folha1", data=df_atualizado)
  st.success(f"✅ {tipo} registrada às {hora_atual}!")


st.title("⏰ Registro de Ponto")

observacao = st.text_input(
    "Observação (opcional):", placeholder="Ex: Home office, consulta..."
)

col1, col2 = st.columns(2)
with col1:
  if st.button("🟢 ENTRADA", use_container_width=True):
    registrar_ponto("Entrada", observacao)

with col2:
  if st.button("🔴 SAÍDA", use_container_width=True):
    registrar_ponto("Saída", observacao)

st.divider()

st.subheader("📋 Histórico")
df = carregar_dados()
df = df.dropna(how="all")

if not df.empty:
  st.dataframe(df.iloc[::-1], use_container_width=True, hide_index=True)

  with st.expander("🗑️ Excluir um registro"):
    opcoes = [
        f"{i} | {row['Data']} às {row['Hora']} ({row['Tipo']})"
        for i, row in df.iterrows()
    ]
    escolha = st.selectbox("Selecione o registro:", opcoes[::-1])

    if st.button("Confirmar Exclusão", type="primary"):
      indice_para_apagar = int(escolha.split(" | ")[0])
      df = df.drop(indice_para_apagar)
      conn.update(worksheet="Folha1", data=df)
      st.rerun()
else:
  st.info("Ainda não existem registros na planilha.")

