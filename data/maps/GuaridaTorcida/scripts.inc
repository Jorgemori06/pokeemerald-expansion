GuaridaTorcida_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, GuaridaTorcida_OnTransition
	.byte 0

@ Dualocke: GUARIDA TORCIDA, un lugar del Ultravuelo (tools/dualocke/crear_ultravuelo.py).
@ El dominante: un Pokémon fuerte con aura (settotemboost), que se puede capturar y deja premio, como los guardianes
@ de las islas del ferry (data/scripts/dualocke_islas.inc). Con semilla sale otro fuerte (estaticos.py, islas()).
GuaridaTorcida_OnTransition:
	setvar VAR_0x8004, SPECIES_ABOMASNOW
	special Dualocke_GraficoPokemonIsla
	copyvar VAR_OBJ_GFX_ID_0, VAR_RESULT
	end

GuaridaTorcida_EventScript_Dominante::
	lock
	setvar VAR_TEMP_8, SPECIES_ABOMASNOW
	setvar VAR_TEMP_9, ITEM_NEVER_MELT_ICE
	call Dualocke_EventScript_AvisoDominante
	setwildbattle SPECIES_ABOMASNOW, 81
	call Dualocke_EventScript_AuraDominante
	dowildbattle
	call Dualocke_EventScript_ResultadoIsla
	goto_if_eq VAR_RESULT, FALSE, GuaridaTorcida_EventScript_DominanteSigue
	setflag FLAG_DUALOCKE_DOMINANTE_TORCIDA
	call Dualocke_EventScript_PremioIsla
	release
	end

GuaridaTorcida_EventScript_DominanteSigue::
	release
	end
