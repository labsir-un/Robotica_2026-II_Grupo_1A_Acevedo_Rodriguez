' LIBRERIA CABALLO 6x5 - se usa de forma parecida a Pallet
'   PreparaTablero(j4Neutro, j4Max)   carga y revisa Tablero.pts
'   DefineCaballo(fila, col)          calcula la ruta (como definir un Pallet)
'   PuntoCaballo(paso)                numero del punto de ese paso (1..30)
'   IrPaso(paso)                      salta a ese paso vigilando J4

Global Integer gVis(6, 5)
Global Integer gSaltoF(8)
Global Integer gSaltoC(8)
Global Integer gRutaF(30)
Global Integer gRutaC(30)
Global Integer gCandF(30, 8)
Global Integer gCandC(30, 8)
Global Integer gNum(30)
Global Integer gSig(30)

Global Boolean gTableroListo
Global Boolean gRutaLista
Global Real gLimNeutro
Global Real gLimMax

Function PreparaTablero(j4Neutro As Real, j4Max As Real) As Boolean
    Integer nIdx
    Real angJ4

    PreparaTablero = False
    gTableroListo = False
    gLimNeutro = j4Neutro
    gLimMax = j4Max

    LoadPoints "Tablero.pts"
    Motor On
    Power Low
    Speed 10
    Accel 10, 10
    Tool 1

    For nIdx = 101 To 130
        If Not PDef(P(nIdx)) Then
            Print "Falta el punto P", nIdx
            Exit Function
        EndIf
        If Not TargetOK(P(nIdx)) Then
            Print "No alcanzable: P", nIdx
            Exit Function
        EndIf
        angJ4 = PAgl(P(nIdx), 4)
        If Abs(angJ4 - gLimNeutro) > gLimMax Then
            Print "J4 fuera del limite en P", nIdx, " J4=", angJ4
            Exit Function
        EndIf
    Next nIdx

    gTableroListo = True
    PreparaTablero = True
Fend

Function DefineCaballo(filaInicial As Integer, colInicial As Integer) As Boolean
    DefineCaballo = False
    gRutaLista = False
    If filaInicial < 1 Or filaInicial > 6 Or colInicial < 1 Or colInicial > 5 Then
        Print "Posicion inicial fuera del tablero 6x5"
        Exit Function
    EndIf
    If Not Resuelve(filaInicial, colInicial) Then
        Print "No hay recorrido desde esa casilla"
        Exit Function
    EndIf
    gRutaLista = True
    DefineCaballo = True
Fend

' Devuelve 101..130, o -1 si no hay ruta o el paso no existe
Function PuntoCaballo(nPaso As Integer) As Integer
    PuntoCaballo = -1
    If Not gRutaLista Then
        Print "Primero ejecute DefineCaballo"
        Exit Function
    EndIf
    If nPaso < 1 Or nPaso > 30 Then
        Print "Paso fuera de rango: ", nPaso
        Exit Function
    EndIf
    PuntoCaballo = 100 + (gRutaF(nPaso) - 1) * 5 + gRutaC(nPaso)
Fend

Function IrPaso(nPaso As Integer) As Boolean
    Integer nIdx
    Real angJ4

    IrPaso = False
    If Not gTableroListo Then
        Print "Primero ejecute PreparaTablero"
        Exit Function
    EndIf
    nIdx = PuntoCaballo(nPaso)
    If nIdx < 0 Then
        Exit Function
    EndIf
    Print "Paso ", nPaso, " -> (", gRutaF(nPaso), ",", gRutaC(nPaso), ") P", nIdx
    Jump P(nIdx) LimZ 0
    angJ4 = Agl(4)
    If Abs(angJ4 - gLimNeutro) > gLimMax + 1.0 Then
        Print "J4 fuera del limite: ", angJ4
        Exit Function
    EndIf
    IrPaso = True
Fend

Function IniciaSaltos
    gSaltoF(1) = 2
    gSaltoC(1) = 1
    gSaltoF(2) = 1
    gSaltoC(2) = 2
    gSaltoF(3) = -1
    gSaltoC(3) = 2
    gSaltoF(4) = -2
    gSaltoC(4) = 1
    gSaltoF(5) = -2
    gSaltoC(5) = -1
    gSaltoF(6) = -1
    gSaltoC(6) = -2
    gSaltoF(7) = 1
    gSaltoC(7) = -2
    gSaltoF(8) = 2
    gSaltoC(8) = -1
Fend

Function Libre(nF As Integer, nC As Integer) As Boolean
    Libre = False
    If nF >= 1 And nF <= 6 And nC >= 1 And nC <= 5 Then
        If gVis(nF, nC) = 0 Then
            Libre = True
        EndIf
    EndIf
Fend

Function Grado(nF As Integer, nC As Integer) As Integer
    Integer nJ
    Integer nTot
    nTot = 0
    For nJ = 1 To 8
        If Libre(nF + gSaltoF(nJ), nC + gSaltoC(nJ)) Then
            nTot = nTot + 1
        EndIf
    Next nJ
    Grado = nTot
Fend

' True si desde (actF, actC) ya es imposible completar el recorrido
Function SinSalida(actF As Integer, actC As Integer) As Boolean
    Integer nF
    Integer nC
    Integer nG
    Integer nFinales
    Integer difF
    Integer difC

    nFinales = 0
    For nF = 1 To 6
        For nC = 1 To 5
            If gVis(nF, nC) = 0 Then
                nG = Grado(nF, nC)
                difF = Abs(nF - actF)
                difC = Abs(nC - actC)
                If (difF = 1 And difC = 2) Or (difF = 2 And difC = 1) Then
                    nG = nG + 1
                EndIf
                If nG = 0 Then
                    SinSalida = True
                    Exit Function
                EndIf
                If nG = 1 Then
                    nFinales = nFinales + 1
                EndIf
            EndIf
        Next nC
    Next nF
    SinSalida = (nFinales > 1)
Fend

' Candidatos del nivel ordenados por grado (Warnsdorff)
Function Candidatos(nNivel As Integer)
    Integer nJ
    Integer nF
    Integer nC
    Integer nG
    Integer nPos
    Integer nTot
    Integer pesos(8)
    Boolean bMover

    nTot = 0
    For nJ = 1 To 8
        nF = gRutaF(nNivel) + gSaltoF(nJ)
        nC = gRutaC(nNivel) + gSaltoC(nJ)
        If Libre(nF, nC) Then
            nG = Grado(nF, nC)
            nPos = nTot + 1
            bMover = (nPos > 1)
            Do While bMover
                If pesos(nPos - 1) > nG Then
                    pesos(nPos) = pesos(nPos - 1)
                    gCandF(nNivel, nPos) = gCandF(nNivel, nPos - 1)
                    gCandC(nNivel, nPos) = gCandC(nNivel, nPos - 1)
                    nPos = nPos - 1
                    bMover = (nPos > 1)
                Else
                    bMover = False
                EndIf
            Loop
            pesos(nPos) = nG
            gCandF(nNivel, nPos) = nF
            gCandC(nNivel, nPos) = nC
            nTot = nTot + 1
        EndIf
    Next nJ
    gNum(nNivel) = nTot
    gSig(nNivel) = 1
Fend

Function Resuelve(filaInicial As Integer, colInicial As Integer) As Boolean
    Integer nF
    Integer nC
    Integer nNivel
    Integer nK
    Boolean bPoda

    IniciaSaltos
    For nF = 1 To 6
        For nC = 1 To 5
            gVis(nF, nC) = 0
        Next nC
    Next nF

    nNivel = 1
    gRutaF(1) = filaInicial
    gRutaC(1) = colInicial
    gVis(filaInicial, colInicial) = 1
    Candidatos(1)

    Do While nNivel >= 1 And nNivel < 30
        If gSig(nNivel) <= gNum(nNivel) Then
            nK = gSig(nNivel)
            gSig(nNivel) = nK + 1
            nF = gCandF(nNivel, nK)
            nC = gCandC(nNivel, nK)
            gVis(nF, nC) = 1
            bPoda = False
            If nNivel < 29 Then
                bPoda = SinSalida(nF, nC)
            EndIf
            If bPoda Then
                gVis(nF, nC) = 0
            Else
                nNivel = nNivel + 1
                gRutaF(nNivel) = nF
                gRutaC(nNivel) = nC
                If nNivel < 30 Then
                    Candidatos(nNivel)
                EndIf
            EndIf
        Else
            gVis(gRutaF(nNivel), gRutaC(nNivel)) = 0
            nNivel = nNivel - 1
        EndIf
    Loop
    Resuelve = (nNivel = 30)
Fend
