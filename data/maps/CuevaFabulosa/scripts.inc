CuevaFabulosa_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, CuevaFabulosa_OnTransition
	.byte 0

@ Dualocke: CUEVA FABULOSA, un lugar del Ultravuelo (tools/dualocke/crear_ultravuelo.py).
@ El dominante: un Pokémon fuerte con aura (settotemboost), que se puede capturar y deja premio, como los guardianes
@ de las islas del ferry (data/scripts/dualocke_islas.inc). Con semilla sale otro fuerte (estaticos.py, islas()).
CuevaFabulosa_OnTransition:
	setvar VAR_0x8004, SPECIES_KOMMO_O
	special Dualocke_GraficoPokemonIsla
	copyvar VAR_OBJ_GFX_ID_0, VAR_RESULT
	end

CuevaFabulosa_EventScript_Dominante::
	lock
	setvar VAR_TEMP_8, SPECIES_KOMMO_O
	setvar VAR_TEMP_9, ITEM_DRAGON_FANG
	call Dualocke_EventScript_AvisoDominante
	setwildbattle SPECIES_KOMMO_O, 81
	call Dualocke_EventScript_AuraDominante
	dowildbattle
	call Dualocke_EventScript_ResultadoIsla
	goto_if_eq VAR_RESULT, FALSE, CuevaFabulosa_EventScript_DominanteSigue
	setflag FLAG_DUALOCKE_DOMINANTE_FABULOSA
	call Dualocke_EventScript_PremioIsla
	release
	end

CuevaFabulosa_EventScript_DominanteSigue::
	release
	end
