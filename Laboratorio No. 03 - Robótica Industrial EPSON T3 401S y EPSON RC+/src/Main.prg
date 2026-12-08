' RETO: DOS HUEVOS ALTERNADOS CON SALTOS DE CABALLO
' Antes de ejecutar: un huevo en (1,5) y otro en (6,1)
' DO_09: On = tomar huevo   Off = soltar huevo

Global Integer gHuevoF(2, 30)
Global Integer gHuevoC(2, 30)

Function main
    Integer nPaso
	GeneraTablero(0, 180)
    On DO_09
    If Not PreparaTablero(0.0, 90.0) Then
        Exit Function
    EndIf
    Home

    If Not GuardaRuta(1, 1, 5) Then
        Exit Function
    EndIf
    If Not GuardaRuta(2, 6, 1) Then
        Exit Function
    EndIf
    If Not RutasSinChoque Then
        Exit Function
    EndIf

    For nPaso = 1 To 29
        If Not MueveHuevo(1, nPaso) Then
            Exit Function
        EndIf
        If Not MueveHuevo(2, nPaso) Then
            Exit Function
        EndIf
    Next nPaso
	On DO_09
    Home
    Print "Reto completado: cada huevo recorrio las 30 posiciones."
Fend

' Calcula la ruta con DefineCaballo y la guarda para un huevo
Function GuardaRuta(nHuevo As Integer, nFila As Integer, nCol As Integer) As Boolean
    Integer nPaso

    GuardaRuta = False
    If Not DefineCaballo(nFila, nCol) Then
        Exit Function
    EndIf
    For nPaso = 1 To 30
        gHuevoF(nHuevo, nPaso) = gRutaF(nPaso)
        gHuevoC(nHuevo, nPaso) = gRutaC(nPaso)
    Next nPaso
    GuardaRuta = True
Fend

' Simula la alternancia: ningun huevo puede caer donde esta el otro
Function RutasSinChoque As Boolean
    Integer nPaso

    RutasSinChoque = False
    If gHuevoF(1, 1) = gHuevoF(2, 1) And gHuevoC(1, 1) = gHuevoC(2, 1) Then
        Print "Los dos huevos inician en la misma casilla"
        Exit Function
    EndIf
    For nPaso = 1 To 29
        ' Se mueve el huevo 1 mientras el 2 sigue en nPaso
        If gHuevoF(1, nPaso + 1) = gHuevoF(2, nPaso) And gHuevoC(1, nPaso + 1) = gHuevoC(2, nPaso) Then
            Print "Choque: huevo 1 en el movimiento ", nPaso
            Exit Function
        EndIf
        ' Se mueve el huevo 2 con el 1 ya en nPaso + 1
        If gHuevoF(2, nPaso + 1) = gHuevoF(1, nPaso + 1) And gHuevoC(2, nPaso + 1) = gHuevoC(1, nPaso + 1) Then
            Print "Choque: huevo 2 en el movimiento ", nPaso
            Exit Function
        EndIf
    Next nPaso
    RutasSinChoque = True
Fend

' Salta a una casilla usando los puntos seguros y vigila J4
Function IrCasilla(nFila As Integer, nCol As Integer) As Boolean
    Integer nIdx
    Real angJ4

    IrCasilla = False
    nIdx = 100 + (nFila - 1) * 5 + nCol
    Jump P(nIdx) LimZ 0
    angJ4 = Agl(4)
    If Abs(angJ4 - gLimNeutro) > gLimMax + 1.0 Then
        Print "J4 fuera del limite: ", angJ4
        Exit Function
    EndIf
    IrCasilla = True
Fend

' Lleva un huevo desde su casilla nPaso hasta la casilla nPaso + 1
Function MueveHuevo(nHuevo As Integer, nPaso As Integer) As Boolean
    MueveHuevo = False
    Print "Huevo ", nHuevo, ": (", gHuevoF(nHuevo, nPaso), ",", gHuevoC(nHuevo, nPaso), ") -> (", gHuevoF(nHuevo, nPaso + 1), ",", gHuevoC(nHuevo, nPaso + 1), ")"

    If Not IrCasilla(gHuevoF(nHuevo, nPaso), gHuevoC(nHuevo, nPaso)) Then
        Exit Function
    EndIf
    Off DO_09
    Wait 0.5

    If Not IrCasilla(gHuevoF(nHuevo, nPaso + 1), gHuevoC(nHuevo, nPaso + 1)) Then
        Exit Function
    EndIf
    On DO_09
    Wait 0.5

    MueveHuevo = True
Fend
