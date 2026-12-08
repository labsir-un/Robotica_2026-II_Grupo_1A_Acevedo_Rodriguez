' LIBRERIA PUNTOS - genera, verifica y guarda Tablero.pts
' Referencias (en robot1.pts):
'   Origen = casilla (1,1)  PuntoX = casilla (6,1)  PuntoY = casilla (1,5)
' P98 es auxiliar (se sobrescribe)
' Tablero.pts solo se reescribe si todo sale bien y usted lo confirma

Function GeneraTablero(j4Neutro As Real, j4Max As Real) As Boolean
    Integer nFila
    Integer nCol
    Integer nIdx
    Integer nFallos
    Integer nResp
    Real angJ4

    GeneraTablero = False
    gTableroListo = False

    ' Referencias recien ensenadas
    LoadPoints "robot1.pts"
    If Not PDef(Origen) Or Not PDef(PuntoX) Or Not PDef(PuntoY) Then
        Print "Faltan Origen, PuntoX o PuntoY en robot1.pts"
        Exit Function
    EndIf

    Off DO_09
    Motor On
    Power Low
    Speed 10
    Accel 10, 10
    Tool 1
    Home

    ' 1) Calcular los 30 puntos
    Pallet 1, Origen, PuntoX, PuntoY, 6, 5
    nFallos = 0
    For nFila = 1 To 6
        For nCol = 1 To 5
            nIdx = 100 + (nFila - 1) * 5 + nCol
            P(nIdx) = Pallet(1, nFila, nCol)
            If ModificaU(nIdx, j4Neutro, j4Max) Then
                Print "OK    (", nFila, ",", nCol, ") P", nIdx, " U=", CU(P(nIdx)), " J4=", PAgl(P(nIdx), 4)
            Else
                Print "FALLA (", nFila, ",", nCol, ") P", nIdx
                nFallos = nFallos + 1
            EndIf
        Next nCol
    Next nFila
    If nFallos > 0 Then
        Print "Casillas sin solucion: ", nFallos, ". Tablero.pts NO se modifico."
        Exit Function
    EndIf

    ' 2) Recorrerlos todos para verificarlos
    For nIdx = 101 To 130
        Print "Verificando P", nIdx
        Jump P(nIdx) LimZ 0
        angJ4 = Agl(4)
        If Abs(angJ4 - j4Neutro) > j4Max + 1.0 Then
            Print "J4 fuera del limite: ", angJ4, ". Tablero.pts NO se modifico."
            Exit Function
        EndIf
        Wait 0.5
    Next nIdx
    Home

    ' 3) Confirmacion visual antes de reescribir el archivo
    MsgBox "El recorrido fue seguro? Desea reescribir Tablero.pts?", MB_ICONQUESTION + MB_YESNO, "Tablero", nResp
    If nResp <> IDYES Then
        Print "Cancelado. Tablero.pts NO se modifico."
        Exit Function
    EndIf

    SavePoints "Tablero.pts"
    Print "Tablero.pts reescrito con los puntos nuevos."
    GeneraTablero = True
Fend

' Entre todas las poses alcanzables de P(nPunto), elige la que deja
' J4 mas cerca del neutro. Descarta las que superan j4Max.
Function ModificaU(nPunto As Integer, j4Neutro As Real, j4Max As Real) As Boolean
    Real tlX
    Real tlY
    Real dirTool
    Real angIdeal
    Real angPrueba
    Real rDesv
    Real angJ4
    Real rGiro
    Real rCosto
    Real mejorCosto
    Real mejorU
    Integer mejorMano
    Integer nK
    Integer nT
    Integer nMano
    Boolean bHay
    Integer manoPref

    manoPref = 1          ' codo preferido: 1 = Righty, 2 = Lefty

    P98 = TLSet(1)
    tlX = CX(P98)
    tlY = CY(P98)
    dirTool = 0.0
    If Abs(tlX) + Abs(tlY) > 0.001 Then
        dirTool = RadToDeg(Atan2(tlX, tlY))
    EndIf

    angIdeal = RadToDeg(Atan2(CX(P(nPunto)), CY(P(nPunto))))
    angIdeal = angIdeal + CU(P98) - dirTool
    Do While angIdeal > 180.0
        angIdeal = angIdeal - 360.0
    Loop
    Do While angIdeal < -180.0
        angIdeal = angIdeal + 360.0
    Loop

    bHay = False
    mejorCosto = 99999.0
    For nK = -36 To 36
        rDesv = nK * 5.0
        For nT = -1 To 1
            angPrueba = angIdeal + rDesv + nT * 360.0
            For nMano = 1 To 2
                CU(P(nPunto)) = angPrueba
                If nMano = 1 Then
                    Hand P(nPunto), Righty
                Else
                    Hand P(nPunto), Lefty
                EndIf
                If TargetOK(P(nPunto)) Then
                    angJ4 = PAgl(P(nPunto), 4)
                    rGiro = Abs(angJ4 - j4Neutro)
                    If rGiro <= j4Max Then
                        rCosto = rGiro + 0.05 * Abs(rDesv)
                        If nMano <> manoPref Then
                            rCosto = rCosto + 30.0
                        EndIf
                        If rCosto < mejorCosto Then
                            mejorCosto = rCosto
                            mejorU = angPrueba
                            mejorMano = nMano
                            bHay = True
                        EndIf
                    EndIf
                EndIf
            Next nMano
        Next nT
    Next nK

    If bHay Then
        CU(P(nPunto)) = mejorU
        If mejorMano = 1 Then
            Hand P(nPunto), Righty
        Else
            Hand P(nPunto), Lefty
        EndIf
    EndIf
    ModificaU = bHay
Fend
