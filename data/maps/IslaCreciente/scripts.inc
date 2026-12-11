IslaCreciente_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, IslaCreciente_OnTransition
	.byte 0

@ Dualocke: ISLA CRECIENTE, un lugar del Ultravuelo (tools/dualocke/crear_ultravuelo.py).
@ El dominante: un Pokémon fuerte con aura (settotemboost), que se puede capturar y deja premio, como los guardianes
@ de las islas del ferry (data/scripts/dualocke_islas.inc). Con semilla sale otro fuerte (estaticos.py, islas()).
IslaCreciente_OnTransition:
	setvar VAR_0x8004, SPECIES_ALAKAZAM
	special Dualocke_GraficoPokemonIsla
	copyvar VAR_OBJ_GFX_ID_0, VAR_RESULT
	end

IslaCreciente_EventScript_Dominante::
	lock
	setvar VAR_TEMP_8, SPECIES_ALAKAZAM
	setvar VAR_TEMP_9, ITEM_TWISTED_SPOON
	call Dualocke_EventScript_AvisoDominante
	setwildbattle SPECIES_ALAKAZAM, 81
	call Dualocke_EventScript_AuraDominante
	dowildbattle
	call Dualocke_EventScript_ResultadoIsla
	goto_if_eq VAR_RESULT, FALSE, IslaCreciente_EventScript_DominanteSigue
	setflag FLAG_DUALOCKE_DOMINANTE_CRECIENTE
	call Dualocke_EventScript_PremioIsla
	release
	end

IslaCreciente_EventScript_DominanteSigue::
	release
	end
