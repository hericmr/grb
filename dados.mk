# Regras que recriam os dados a partir das fontes. Só valem com `make REGERAR=1 ALVO`.
# Um clone novo tem todas as datas iguais; se estas regras valessem sempre, o make
# tentaria refazer dados que já estão prontos. Alguns originais (modelos 3D) não vêm
# no repositório: baixe-os das páginas em CREDITOS.md.
# Os ZIPs trocam as datas dos arquivos. Sem as bibliotecas do conversor, os dados
# já prontos são mantidos com um aviso. Uso: $(call converter,módulos,script,saídas)
, := ,
define converter
@if $(PYTHON) -c 'import $(1)' 2>/dev/null; then echo '$(PYTHON) $(2)'; $(PYTHON) $(2); \
elif ls $(3) >/dev/null 2>&1; then echo 'Aviso: $(2) pede os módulos Python $(1). Mantendo os dados já prontos.'; touch $(3); \
else echo 'Falta $@. Instale os módulos Python $(1) para gerar.'; exit 1; fi
endef

dados/relevo.bin dados/mata.png &: relevo.py dados/relevo-correcoes.json dados/mapa.png dados/canais.txt $(wildcard dados/altitude/*.png)
	python3 relevo.py

dados/grama.bin dados/grama.png &: grama.py dados/terreno.bin dados/cidade.txt dados/ruas-sv.txt dados/passeios.txt dados/canais.txt
	$(call converter,shapely$(,)numpy$(,)PIL,grama.py,dados/grama.bin dados/grama.png)

$(CINE) &: cine_arte.py
	python3 cine_arte.py

$(MUSEU) &: museu_pesca.py
	python3 museu_pesca.py

marcos_gerados.h pisos_gerados.h marcos_malhas.h dados/marcos.bin dados/gente.txt dados/monumentos.json $(MARCOS) &: compilar_marcos.py $(wildcard marcos_3d/*.json marcos_3d/malhas/*.json marcos_3d/versoes/*/*.json)
	python3 compilar_marcos.py

dados/forca-tatica.bin referencias/viatura/Forca-Tatica-M16021.glb &: gerar_viatura.py exportar_malha.py dados/forca-tatica.png
	python3 gerar_viatura.py

$(GOL) &: gerar_gol.py exportar_malha.py referencias/veiculos/Volkswagen_Gol.usdz
	$(call converter,pxr$(,)numpy$(,)PIL$(,)fast_simplification,gerar_gol.py,$(GOL))

$(CELTA) &: gerar_celta.py exportar_malha.py referencias/veiculos/low_poly_celta.usdz
	$(call converter,pxr$(,)PIL,gerar_celta.py,$(CELTA))

$(BODHI) &: gerar_bodhi.py exportar_malha.py referencias/arvores/Peepal_Tree.usdz
	$(call converter,pxr$(,)PIL,gerar_bodhi.py,$(BODHI))

$(PONTE) &: gerar_ponte.py referencias/ponte/Ponte_Pencil_com_cabos_NOVO11111.skp
	$(call converter,shapely$(,)numpy$(,)PIL,gerar_ponte.py referencias/ponte/Ponte_Pencil_com_cabos_NOVO11111.skp,$(PONTE))

dados/pontos-onibus.png: pontos_onibus.py
	python3 pontos_onibus.py

$(PORCHAT) &: $(wildcard referencias/ilha/Ilha_Porchat.usdz)
	$(call converter,pxr$(,)numpy$(,)PIL$(,)fast_simplification$(,)scipy$(,)cv2$(,)trimesh$(,)xatlas,gerar_porchat.py referencias/ilha/Ilha_Porchat.usdz,$(PORCHAT))

dados/armas.bin: gerar_armas.py
	python3 gerar_armas.py

dados/fluxo.bin: gerar_fluxo.py dados/osm/camadas.json.gz
	python3 gerar_fluxo.py

dados/inicio.bin dados/partes/indice.js &: web/dividir.py dados/mapa.png dados/terreno.bin
	python3 web/dividir.py

dados/mapa.png dados/ruas-sv.txt &: mapa.py dados/terreno.bin dados/osm/camadas.json.gz
	python3 mapa.py

dados/regiao.png: dados/relevo.bin regiao.py mapa.py dados/osm/camadas.json.gz
	python3 regiao.py

dados/pm.bin dados/pm.png referencias/pm/Policial.glb &: gerar_pm.py personagens.py referencias/pm/prancha.png referencias/personagens/models/crowd_spectator_man_red_shirt_cap.glb
	python3 gerar_pm.py

.PHONY: osm2world
osm2world:
	python3 gerar_osm2world.py
	python3 coberturas.py
