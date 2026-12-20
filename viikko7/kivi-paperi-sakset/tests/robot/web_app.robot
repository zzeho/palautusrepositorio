*** Settings ***
Library           RequestsLibrary
Test Setup        Create API Session
Test Teardown     Delete All Sessions

*** Variables ***
${BASE_URL}       http://127.0.0.1:5001
${SESSION_ALIAS}  rock-paper-scissors

*** Test Cases ***
Home Page Offers All Original Game Modes
    ${response}=    GET On Session    ${SESSION_ALIAS}    /
    Should Be Equal As Integers    ${response.status_code}    200
    Should Contain    ${response.text}    Player vs Player
    Should Contain    ${response.text}    Player vs AI
    Should Contain    ${response.text}    Player vs Improved AI

Human Players Can Play A Round
    ${mode}=    Create Dictionary    mode=a
    ${response}=    POST On Session    ${SESSION_ALIAS}    /start    data=${mode}
    Should Be Equal As Integers    ${response.status_code}    200
    Should Contain    ${response.text}    name="player1_choice"
    Should Contain    ${response.text}    name="player2_choice"

    ${choices}=    Create Dictionary    player1_choice=p    player2_choice=k
    ${response}=    POST On Session    ${SESSION_ALIAS}    /play    data=${choices}
    Should Contain    ${response.text}    Player 1 wins this round!
    Should Contain    ${response.text}    Player 1</span><strong>1</strong>

Simple AI Uses Its Original Move Sequence
    ${mode}=    Create Dictionary    mode=b
    POST On Session    ${SESSION_ALIAS}    /start    data=${mode}

    ${choice}=    Create Dictionary    choice=k
    ${response}=    POST On Session    ${SESSION_ALIAS}    /play    data=${choice}
    Should Contain    ${response.text}    Computer chose <strong>Paper</strong>
    Should Contain    ${response.text}    Computer wins this round!

    ${response}=    POST On Session    ${SESSION_ALIAS}    /play    data=${choice}
    Should Contain    ${response.text}    Computer chose <strong>Scissors</strong>
    Should Contain    ${response.text}    Player 1 wins this round!

Improved AI Reuses Its Move History
    ${mode}=    Create Dictionary    mode=c
    POST On Session    ${SESSION_ALIAS}    /start    data=${mode}

    ${choice}=    Create Dictionary    choice=p
    ${response}=    POST On Session    ${SESSION_ALIAS}    /play    data=${choice}
    Should Contain    ${response.text}    Computer chose <strong>Rock</strong>
    Should Contain    ${response.text}    Player 1 wins this round!

    ${choice}=    Create Dictionary    choice=k
    ${response}=    POST On Session    ${SESSION_ALIAS}    /play    data=${choice}
    Should Contain    ${response.text}    It is a draw!

First Player Wins At Five
    ${mode}=    Create Dictionary    mode=b
    POST On Session    ${SESSION_ALIAS}    /start    data=${mode}

    FOR    ${move}    IN    s    k    p    s    k
        ${choice}=    Create Dictionary    choice=${move}
        ${response}=    POST On Session    ${SESSION_ALIAS}    /play    data=${choice}
    END

    Should Contain    ${response.text}    Player 1 wins the game!
    Should Contain    ${response.text}    Player 1</span><strong>5</strong>
    Should Not Contain    ${response.text}    action="/play"

    ${choice}=    Create Dictionary    choice=k
    ${response}=    POST On Session    ${SESSION_ALIAS}    /play    data=${choice}
    Should Contain    ${response.text}    Player 1</span><strong>5</strong>
    Should Not Contain    ${response.text}    action="/play"

Second Player Wins At Five
    ${mode}=    Create Dictionary    mode=b
    POST On Session    ${SESSION_ALIAS}    /start    data=${mode}

    FOR    ${move}    IN    k    p    s    k    p
        ${choice}=    Create Dictionary    choice=${move}
        ${response}=    POST On Session    ${SESSION_ALIAS}    /play    data=${choice}
    END

    Should Contain    ${response.text}    Computer wins the game!
    Should Contain    ${response.text}    Computer</span><strong>5</strong>
    Should Not Contain    ${response.text}    action="/play"

*** Keywords ***
Create API Session
    Create Session    ${SESSION_ALIAS}    ${BASE_URL}
