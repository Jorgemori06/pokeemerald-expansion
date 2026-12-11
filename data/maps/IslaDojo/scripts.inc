IslaDojo_MapScripts::
	.byte 0

@ Dualocke: ISLA DOJO (tools/dualocke/crear_biomas_rojo_fuego.py). Se llega en barca desde AZULIZA.
IslaDojo_EventScript_BarqueroIda::
	lock
	faceplayer
	msgbox IslaDojo_Text_BarqueroIda, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, IslaDojo_EventScript_BarqueroNo
	msgbox IslaDojo_Text_BarqueroVamos, MSGBOX_DEFAULT
	closemessage
	warp MAP_ISLA_DOJO, 17, 3
	waitstate
	release
	end

IslaDojo_EventScript_BarqueroNo::
	msgbox IslaDojo_Text_BarqueroNo, MSGBOX_DEFAULT
	release
	end

IslaDojo_EventScript_BarqueroVuelta::
	lock
	faceplayer
	msgbox IslaDojo_Text_BarqueroVuelta, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, IslaDojo_EventScript_BarqueroNo
	msgbox IslaDojo_Text_BarqueroVamos, MSGBOX_DEFAULT
	closemessage
	warp MAP_DEWFORD_TOWN, 16, 10
	waitstate
	release
	end

IslaDojo_Text_BarqueroIda:
	.string "En la isla de enfrente hay un\n"
	.string "dojo antiguo.\p"
	.string "Dicen que allí entrena un POKéMON\n"
	.string "que tumba a quien se le acerque.\p"
	.string "¿Te llevo a la ISLA DOJO?$"

IslaDojo_Text_BarqueroNo:
	.string "Aquí estaré cuando quieras.$"

IslaDojo_Text_BarqueroVamos:
	.string "¡Agárrate fuerte!$"

IslaDojo_Text_BarqueroVuelta:
	.string "¿Volvemos a PUEBLO AZULIZA?$"
