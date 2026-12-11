LlanuraIgnota_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, LlanuraIgnota_OnTransition
	.byte 0

@ Dualocke: LLANURA IGNOTA, un lugar del Ultravuelo (tools/dualocke/crear_ultravuelo.py).
@ El dominante: un Pokémon fuerte con aura (settotemboost), que se puede capturar y deja premio, como los guardianes
@ de las islas del ferry (data/scripts/dualocke_islas.inc). Con semilla sale otro fuerte (estaticos.py, islas()).
LlanuraIgnota_OnTransition:
	setvar VAR_0x8004, SPECIES_GALLADE
	special Dualocke_GraficoPokemonIsla
	copyvar VAR_OBJ_GFX_ID_0, VAR_RESULT
	end

LlanuraIgnota_EventScript_Dominante::
	lock
	setvar VAR_TEMP_8, SPECIES_GALLADE
	setvar VAR_TEMP_9, ITEM_EXPERT_BELT
	call Dualocke_EventScript_AvisoDominante
	setwildbattle SPECIES_GALLADE, 81
	call Dualocke_EventScript_AuraDominante
	dowildbattle
	call Dualocke_EventScript_ResultadoIsla
	goto_if_eq VAR_RESULT, FALSE, LlanuraIgnota_EventScript_DominanteSigue
	setflag FLAG_DUALOCKE_DOMINANTE_LLANURA
	call Dualocke_EventScript_PremioIsla
	release
	end

LlanuraIgnota_EventScript_DominanteSigue::
	release
	end
