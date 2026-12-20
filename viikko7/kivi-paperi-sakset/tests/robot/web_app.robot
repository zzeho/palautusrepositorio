*** Settings ***
Library           RequestsLibrary
Library           String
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

Game Page Shows Only The Previous Five Moves Per Player
    ${mode}=    Create Dictionary    mode=a
    POST On Session    ${SESSION_ALIAS}    /start    data=${mode}

    ${choices}=    Create Dictionary    player1_choice=s    player2_choice=p
    POST On Session    ${SESSION_ALIAS}    /play    data=${choices}
    ${choices}=    Create Dictionary    player1_choice=k    player2_choice=k
    FOR    ${round}    IN RANGE    5
        ${response}=    POST On Session    ${SESSION_ALIAS}    /play    data=${choices}
    END

    Should Contain    ${response.text}    Previous five moves
    ${rock_count}=    Get Count    ${response.text}    <li>Rock</li>
    Should Be Equal As Integers    ${rock_count}    10
    Should Not Contain    ${response.text}    <li>Scissors</li>
    Should Not Contain    ${response.text}    <li>Paper</li>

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

Game Ends Only After The Win And Lead Requirements Are Met
    Verify Game Ends Only After A Two-Win Lead    player1

Player 2 Can Win And Further Rounds Are Blocked
    Verify Game Ends Only After A Two-Win Lead    player2

*** Keywords ***
Create API Session
    Create Session    ${SESSION_ALIAS}    ${BASE_URL}

Verify Game Ends Only After A Two-Win Lead
    [Arguments]    ${expected_winner}
    ${mode}=    Create Dictionary    mode=a
    POST On Session    ${SESSION_ALIAS}    /start    data=${mode}

    IF    $expected_winner == 'player1'
        ${other_winner}=    Set Variable    player2
        ${winner_name}=    Set Variable    Player 1
    ELSE
        ${other_winner}=    Set Variable    player1
        ${winner_name}=    Set Variable    Player 2
    END

    ${response}=    Play Round Won By    ${expected_winner}
    ${response}=    Play Round Won By    ${expected_winner}
    Should Contain    ${response.text}    action="/play"
    Should Not Contain    ${response.text}    wins the game!

    ${response}=    Play Round Won By    ${other_winner}
    Should Contain    ${response.text}    action="/play"
    Should Not Contain    ${response.text}    wins the game!

    ${response}=    Play Round Won By    ${expected_winner}
    Should Contain    ${response.text}    ${winner_name} wins the game!
    Should Not Contain    ${response.text}    action="/play"

    ${finished_page}=    Set Variable    ${response.text}
    ${response}=    Play Round Won By    ${other_winner}
    Should Be Equal    ${response.text}    ${finished_page}

Play Round Won By
    [Arguments]    ${winner}
    IF    $winner == 'player1'
        ${choices}=    Create Dictionary    player1_choice=p    player2_choice=k
    ELSE
        ${choices}=    Create Dictionary    player1_choice=k    player2_choice=p
    END
    ${response}=    POST On Session    ${SESSION_ALIAS}    /play    data=${choices}
    RETURN    ${response}
