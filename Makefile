.DEFAULT_GOAL := santos
PYTHON ?= python3
# Os dados prontos vêm no repositório. Para refazê-los: make REGERAR=1 ALVO (veja dados.mk).
NATIVE = .build/native
LIBS = $(NATIVE)/libmecanica.a $(NATIVE)/libJolt.a
MEC = mecanica/carro.cpp mecanica/animacao.cpp mecanica/fisica.h mecanica/animacao.h mecanica/CMakeLists.txt


CINE = dados/cine-arte.png dados/cine-posto.png dados/cine-salva.png dados/cine-pedra.png dados/cine-reboco.png

MUSEU = dados/museu-reboco.png dados/museu-telha.png dados/museu-janela.png dados/museu-porta.png

MARCOS = $(wildcard dados/marco-nm-*.png) dados/marco-biquinha-azulejo.png dados/marco-bloco-cimento.png dados/marco-chorinho-faixa.png dados/marco-concreto.png dados/marco-diana-placa.png dados/marco-engenho-placa.png dados/marco-fazenda-terreo.png dados/marco-fazenda-vao.png dados/marco-garrafao-placa.png dados/marco-lagoa-gruta.png dados/marco-lagoa-lona.png dados/marco-lagoa-placa.png dados/marco-martim-letreiro.png dados/marco-martim-mural.png dados/marco-martim-predio.png dados/marco-memorial-letreiro.png dados/marco-memorial-vao.png dados/marco-novo-horizonte.png dados/marco-palmares-cor.png dados/marco-palmares-mao.png dados/marco-palmares-picho.png dados/marco-palmares-placa.png dados/marco-paralelepipedo.png dados/marco-pedra-bruta.png dados/marco-reboucas-friso.png dados/marco-reboucas-placa.png dados/marco-saibro.png dados/marco-sapo-placa.png dados/marco-seixo.png dados/marco-sesc-letreiro.png dados/marco-sesc-ondas.png dados/marco-sesc-trelica.png dados/marco-sesc-vidro.png dados/marco-santacasa-vao.png dados/marco-santacasa-par.png dados/marco-santacasa-grade.png dados/marco-santacasa-nome.png dados/marco-santacasa-cristo.png dados/marco-paqueta-frase.png dados/marco-paqueta-nicho.png dados/marco-forte-cal.png dados/marco-laje-mar.png dados/marco-pratico-mar.png dados/marco-pratico-vela.png dados/marco-pratico-nome.png dados/marco-pratico-traco.png dados/marco-placa-iemanja.png dados/marco-placa-zito.png dados/marco-placa-portuario.png dados/marco-mac-praia.png dados/marco-sobremesas.png dados/marco-drive.png dados/marco-placa-biblioteca.png dados/marco-bonde.png dados/marco-coliseu.png dados/marco-relogio.png dados/marco-azulejo.png dados/marco-porta-vinho.png dados/marco-reboco-branco.png dados/marco-pedra-gotica.png dados/marco-pedra-clara.png dados/marco-telha.png dados/marco-janela-colonial.png dados/marco-janela-gotica.png dados/marco-porta-colonial.png dados/marco-porta-gotica.png dados/marco-rosacea.png dados/marco-oculo-colonial.png dados/marco-aquario-parede.png dados/marco-aquario-placa.png dados/marco-bolsa-granito.png dados/marco-bolsa-janela.png dados/marco-bolsa-vitral.png dados/marco-pinacoteca-vitral.png dados/marco-vila-escudo.png dados/marco-concha-painel.png dados/marco-placa-pinacoteca.png dados/marco-posto6.png dados/marco-bib-cartaz.png dados/marco-outeiro-parede.png dados/marco-outeiro-janela.png dados/marco-concreto-mar.png dados/marco-placa-orquidario.png dados/marco-concreto-bruto.png dados/marco-placa-teatro-mun.png dados/marco-placa-patricia.png dados/marco-embare-frente.png dados/marco-embare-galeria.png dados/marco-embare-janela.png dados/marco-embare-pedra.png dados/marco-embare-telha.png dados/marco-embare-torre.png dados/marco-brecho-lateral.png dados/marco-brecho-placa.png dados/marco-burakos-lambe.png dados/marco-burakos-placa.png dados/marco-choro-painel.png dados/marco-choro-placa.png dados/marco-choro-retrato.png dados/marco-dique-grafite.png dados/marco-dique-placa.png dados/marco-pastilha-branca.png dados/marco-pastilha-marrom.png dados/marco-pastilha-vinho.png dados/marco-pina-faixa.png dados/marco-pina-janela.png dados/marco-pina-nome.png dados/marco-pina-parede.png dados/marco-pina-piso.png dados/marco-pina-telha.png dados/marco-pina-vitral.png dados/marco-posto-1.png dados/marco-posto-2.png dados/marco-posto-3.png dados/marco-posto-5.png dados/marco-posto-7.png dados/marco-posto-adaptado.png dados/marco-posto-bombeiros.png dados/marco-posto-cruz.png dados/marco-posto-gibiteca.png dados/marco-posto-mural.png dados/marco-posto-nautica.png dados/marco-posto-onda.png dados/marco-posto-pedra-azul.png dados/marco-posto-pedra-branca.png dados/marco-posto-radical.png dados/marco-ripa-dique.png dados/marco-tenda-faixa.png dados/marco-tenda-numero.png dados/marco-tijolinho-branco.png dados/marco-tijolo-dique.png dados/marco-trabulsi-botecos.png dados/marco-trabulsi-creme.png dados/marco-trabulsi-laranja.png dados/marco-trabulsi-lojas.png dados/marco-trabulsi-mosaico.png dados/marco-trabulsi-paver.png dados/marco-trabulsi-verde.png dados/marco-andradas-1822.png dados/marco-andradas-calabouco.png dados/marco-andradas-granito.png dados/marco-andradas-povo.png dados/marco-andradas-santos.png dados/marco-andradas-tribuna.png dados/marco-orla-esta-terra.png dados/marco-orla-imigrantes.png dados/marco-orla-martins.png dados/marco-orla-ondas.png dados/marco-orla-pedrinhas.png dados/marco-orla-relogio.png dados/marco-orla-vicente.png dados/marco-orla-granito-verde.png dados/marco-orla-tamandare.png dados/marco-orla-chegada.png dados/marco-orla-dumont.png dados/marco-orla-paralelepipedo.png dados/marco-orla-assinatura.png dados/marco-quilombo-tijolo.png dados/marco-quilombo-placa.png dados/marco-quilombo-marco.png dados/marco-busto-fabio.png dados/marco-busto-granito.png dados/marco-busto-feb.png dados/marco-jabaquara-1.png dados/marco-jabaquara-2.png dados/marco-jabaquara-3.png dados/marco-jabaquara-4.png dados/marco-jabaquara-5.png dados/marco-jabaquara-piso.png dados/marco-jabaquara-marco.png dados/marco-voturua-placa.png dados/marco-escola-andradas.png dados/marco-escola-centro.png dados/marco-primo-muro.png dados/marco-primo-mural.png dados/marco-primo-nome.png dados/marco-lamec-pastilha.png dados/marco-lamec-nome.png dados/marco-lamec-ensino.png dados/marco-lamec-cartaz.png dados/marco-porchat-placa.png dados/marco-carmelita-placa.png dados/marco-aquario-golfinhos.png dados/marco-aquario-manta.png dados/marco-aquario-letreiro.png dados/marco-aquario-banco.png dados/marco-aquario-escotilhas.png dados/marco-canada-nome.png dados/marco-lourdes-nome.png dados/marco-paulogomes-nome.png dados/marco-paulogomes-muro.png dados/marco-escolaverde-tijolo.png dados/marco-escolaverde-tela.png dados/marco-escolaverde-nome.png dados/marco-estivadores-brise.png dados/marco-estivadores-vidro.png dados/marco-estivadores-logo.png dados/marco-upa-pastilha.png dados/marco-upa-24h.png dados/marco-upa-santos.png dados/marco-upa-sus.png dados/marco-upa-leste-nome.png dados/marco-upa-verde.png dados/marco-upa-branca.png dados/marco-upa-central-nome.png dados/marco-upa-central-totem.png dados/marco-upa-noroeste-nome.png dados/marco-poli-pontapraia.png dados/marco-poli-embare.png dados/marco-poli-jade.png dados/marco-poli-jabaquara.png dados/marco-poli-lusiada.png dados/marco-poli-estuario.png dados/marco-poli-turquesa.png dados/marco-poli-branca.png dados/marco-poli-saobento.png dados/marco-poli-escura.png dados/marco-poli-brise.png dados/marco-poli-petroleo.png dados/marco-poli-instituto.png dados/marco-poli-pedra.png dados/marco-poli-monteserrat.png dados/marco-poli-novacintra.png dados/marco-poli-chumbo.png dados/marco-poli-conselheiro.png dados/marco-poli-gonzaga.png dados/marco-poli-mathias.png dados/marco-poli-agua.png dados/marco-poli-preta.png dados/marco-poli-musgo.png


GOL = dados/volkswagen-gol.bin dados/volkswagen-gol.png

CELTA = dados/celta.bin dados/celta.png

BODHI = dados/bodhi.bin dados/bodhi-mid.bin dados/bodhi.png

PONTE = dados/ponte-pensil.bin dados/ponte-pensil.png

# Refaz os lugares dos abrigos a partir das linhas e do mapa.
.PHONY: gerar-pontos teste-pontos
gerar-pontos: .build/santos-gles
	EGL_PLATFORM=surfaceless .build/santos-gles --gerar-pontos
teste-pontos: .build/santos-gles
	EGL_PLATFORM=surfaceless .build/santos-gles --pontos

.PHONY: teste-ponte
teste-ponte: .build/santos-gles
	EGL_PLATFORM=surfaceless .build/santos-gles --ponte

PORCHAT = dados/porchat.bin dados/porchat-a.png dados/porchat-b.png dados/porchat-c.png
# O modelo original é opcional: sem ele ficam os dados já prontos.

.PHONY: teste-porchat
teste-porchat: .build/santos-gles
	EGL_PLATFORM=surfaceless .build/santos-gles --porchat

.PHONY: teste-viatura
teste-viatura: .build/santos-gles
	EGL_PLATFORM=surfaceless .build/santos-gles --viatura



santos: pontos_onibus.h dados/pontos-onibus.txt dados/pontos-onibus.png pistas.h pistas_geradas.h pisos_gerados.h natacao.h menu_inicial.h dados/capa-grb.png dados/armas.bin dados/areia.png dados/lajota.png dados/pm.bin dados/forca-tatica.bin $(GOL) $(CELTA) $(BODHI) dados/fluxo.bin visibilidade.h pessoas.h dados/pessoas.bin dados/pessoas.png calcada_orla.h dados/calcada-orla.png monumentos.h marcos_lote1.h marcos_lote2.h fonte_sapo.h volume_oval.h esculturas.h edificacoes.h dados/edificacoes.bin cine_arte.h jardim_cine.h jardim_orla.h dados/jardim-orla.txt $(CINE) dados/cine-cartaz.png dados/cine-meia-noite.png museu_pesca.h $(MUSEU) marcos_gerados.h marcos_versoes.h marcos_listas.h marcos_quadras.h marcos_malhas.h $(MARCOS) marcador.h gramado.h dados/grama.bin dados/grama.png dados/mata.png mecanica/touchpad.cpp $(LIBS) $(wildcard mecanica/*.h) main.cpp bandeiras.h relevo.h dados/relevo.bin porchat.h $(PORCHAT) terreno.h navegador.h paisagem.h gonzaga.h ana_costa.h modelos.h arvores.h canais.h muretas.h agua.h onibus.h rua.h combate.h rede.h servidor.h cliente.h sala.h teste_rede.h dados/mapa.png dados/regiao.png dados/ruas-sv.txt
	g++ -O2 -std=c++17 -Wall -Wextra main.cpp mecanica/touchpad.cpp $(LIBS) -o santos $(shell pkg-config --cflags --libs sdl2 gl glu cairo libjpeg xi x11)
teste: santos
	SDL_VIDEODRIVER=offscreen ./santos --teste

.PHONY: web teste-web
web: santos webgl
	python3 web/sala.py
teste-web: santos webgl
	python3 web/teste.py

EMXX ?= em++
WASM = .build/wasm
WASM_LIBS = $(WASM)/libmecanica.a $(WASM)/libJolt.a
$(WASM_LIBS) &: $(MEC)
	emcmake cmake -S mecanica -B $(WASM) -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS="-include type_traits"
	cmake --build $(WASM) -j4
	touch $(WASM_LIBS)
WEB_DADOS = dados/ciclovia-orla.txt dados/pontos-onibus.txt dados/jardim-orla.txt dados/marcos.bin dados/gente.txt dados/moradores.txt dados/trajes.txt dados/porchat.bin dados/ponte-pensil.bin dados/armas.bin dados/gonzaga.bin dados/pm.bin dados/forca-tatica.bin dados/volkswagen-gol.bin dados/volkswagen-gol.png dados/celta.bin dados/celta.png dados/bodhi.bin dados/bodhi-mid.bin dados/bodhi.png dados/fluxo.bin dados/pessoas.bin dados/edificacoes.bin dados/grama.bin dados/relevo.bin dados/inicio.bin dados/cidade.txt dados/ruas-sv.txt dados/linhas.txt dados/passeios.txt dados/canais.txt dados/ilha.bin dados/comercio.txt dados/placas.txt dados/frota-uno.bin dados/frota-civic.bin dados/frota-corolla.bin dados/frota-hilux.bin dados/frota-bus.bin dados/frota-bmw.bin dados/frota-porsche.bin dados/frota-palio.bin dados/frota-camaro.bin
.PHONY: webgl
webgl: $(PORCHAT) dados/pontos-onibus.png dados/ponte-pensil.png dados/copa-morro.png dados/ilha.png dados/areia.png dados/lajota.png dados/pm.png dados/forca-tatica.png dados/volkswagen-gol.png dados/celta.png dados/bodhi.png dados/pessoas.png dados/calcada-orla.png dados/partes/indice.js $(CINE) dados/cine-cartaz.png dados/cine-meia-noite.png $(MUSEU) $(MARCOS) dados/grama.png dados/mata.png web/motor.js web/motor.wasm web/motor.data $(BODHI)
web/motor.js web/motor.wasm web/motor.data &: main.cpp $(wildcard *.h wasm/*.h mecanica/*.h) $(WEB_DADOS) $(WASM_LIBS)
	$(EMXX) main.cpp $(WASM_LIBS) -DSANTOS_WEB -std=c++17 -O3 -sMIN_WEBGL_VERSION=2 -sMAX_WEBGL_VERSION=2 \
	  -sALLOW_MEMORY_GROWTH=1 -sINITIAL_MEMORY=67108864 -sSTACK_SIZE=2097152 -sMODULARIZE=1 \
	  -sEXPORT_NAME=Santos3D -sEXPORTED_RUNTIME_METHODS=cwrap,UTF8ToString,HEAPU8 -sENVIRONMENT=web \
	  -sDYNAMIC_EXECUTION=0 --no-entry $(foreach f,$(WEB_DADOS),--preload-file $(f)) -o web/motor.js

.PHONY: pages teste-grafico
pages: webgl dados/mapa.png dados/regiao.png
	python3 web/arquivos.py
.build/santos-gles: dados/armas.bin dados/pm.bin dados/forca-tatica.bin dados/fluxo.bin main.cpp $(wildcard *.h wasm/*.h mecanica/*.h) $(LIBS) marcos_gerados.h $(MARCOS)
	g++ -std=c++17 -O2 -DSANTOS_WEB main.cpp $(LIBS) -o .build/santos-gles -lEGL -lGLESv2 -lpng
teste-grafico: .build/santos-gles
	EGL_PLATFORM=surfaceless .build/santos-gles
.PHONY: teste-fluxo
teste-fluxo: .build/santos-gles
	EGL_PLATFORM=surfaceless .build/santos-gles --fluxo
.PHONY: desempenho
desempenho: .build/santos-gles
	EGL_PLATFORM=surfaceless .build/santos-gles --desempenho

$(NATIVE)/libJolt.a: mecanica/CMakeLists.txt
	cmake -S mecanica -B $(NATIVE) -DCMAKE_BUILD_TYPE=Release
	cmake --build $(NATIVE) --target Jolt -j4

$(NATIVE)/libmecanica.a: $(MEC) $(NATIVE)/libJolt.a
	cmake -S mecanica -B $(NATIVE) -DCMAKE_BUILD_TYPE=Release
	cmake --build $(NATIVE) -j4
	touch $(NATIVE)/libmecanica.a


.PHONY: teste-carro
teste-carro: $(LIBS)
	g++ -std=c++17 mecanica/teste.cpp $(LIBS) -o $(NATIVE)/teste-carro
	$(NATIVE)/teste-carro


.PHONY: teste-policia
teste-policia: .build/santos-gles
	EGL_PLATFORM=surfaceless .build/santos-gles --policia

.PHONY: teste-dev
teste-dev: .build/santos-gles
	EGL_PLATFORM=surfaceless .build/santos-gles --dev


.PHONY: teste-pm
teste-pm: .build/santos-gles
	EGL_PLATFORM=surfaceless .build/santos-gles --pm

.PHONY: teste-fps
teste-fps: santos .build/santos-gles
	EGL_PLATFORM=surfaceless .build/santos-gles --fps
	SDL_VIDEODRIVER=offscreen ./santos --teste-fps

santos: $(wildcard *.h) $(PONTE) dados/copa-morro.png dados/ilha.bin dados/ilha.png
santos: menu_inicial.h dados/capa-grb.png dados/comercio.txt dados/placas.txt construcoes.h coberturas_geradas.h gonzaga_osm.h dados/gonzaga.bin
.build/santos-gles: $(PONTE) dados/gonzaga.bin dados/copa-morro.png dados/ilha.bin dados/ilha.png

.PHONY: teste-gonzaga
teste-gonzaga: .build/santos-gles
	EGL_PLATFORM=surfaceless .build/santos-gles --gonzaga

.PHONY: teste-cidade
teste-cidade: santos .build/santos-gles
	SDL_VIDEODRIVER=offscreen ./santos --teste-cidade
	EGL_PLATFORM=surfaceless .build/santos-gles --cidade

.PHONY: jogar servir teste-js
jogar: santos
	./santos
servir: webgl
	python3 web/servir.py
teste-js:
	node web/teste-desempenho.cjs

ifdef REGERAR
include dados.mk
endif
