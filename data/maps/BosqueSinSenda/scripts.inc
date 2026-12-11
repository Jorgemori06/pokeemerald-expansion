BosqueSinSenda_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, BosqueSinSenda_OnTransition
	.byte 0

@ Dualocke: BOSQUE SIN SENDA, un lugar del Ultravuelo (tools/dualocke/crear_ultravuelo.py).
@ El dominante: un Pokémon fuerte con aura (settotemboost), que se puede capturar y deja premio, como los guardianes
@ de las islas del ferry (data/scripts/dualocke_islas.inc). Con semilla sale otro fuerte (estaticos.py, islas()).
BosqueSinSenda_OnTransition:
	setvar VAR_0x8004, SPECIES_LUCARIO
	special Dualocke_GraficoPokemonIsla
	copyvar VAR_OBJ_GFX_ID_0, VAR_RESULT
	end

BosqueSinSenda_EventScript_Dominante::
	lock
	setvar VAR_TEMP_8, SPECIES_LUCARIO
	setvar VAR_TEMP_9, ITEM_BLACK_BELT
	call Dualocke_EventScript_AvisoDominante
	setwildbattle SPECIES_LUCARIO, 81
	call Dualocke_EventScript_AuraDominante
	dowildbattle
	call Dualocke_EventScript_ResultadoIsla
	goto_if_eq VAR_RESULT, FALSE, BosqueSinSenda_EventScript_DominanteSigue
	setflag FLAG_DUALOCKE_DOMINANTE_SENDA
	call Dualocke_EventScript_PremioIsla
	release
	end

BosqueSinSenda_EventScript_DominanteSigue::
	release
	end
