#*** Settings ***
#Documentation    A resource file with reusable keywords and variables
#Library          RESTLibrary
#Library          Collections
#Library          ../resources/ContactlistDoppler.py
#Resource         ./api_keywords.robot
#
#*** Variables ***
#${BASEURL}    https://thinking-tester-contact-list.herokuapp.com
#${EMAIL}      None
#${PASSWORD}   None
#
#*** Keywords ***
#JWT Token Setter
#    [Arguments]  ${request info}
#    ${auth_token}=    Execute RC    <<<rc, login request, body, $.token>>>
#    Set To Dictionary   ${request info.requestHeaders}      Authorization=${auth_token}
#    RETURN  ${request info}
#
#Login
#    &{headers}=    Create Dictionary     Content-Type=application/json
#    &{body}=       Create Dictionary     email=${EMAIL}     password=${PASSWORD}
#    Make_HTTP_Request   login request   ${BASEURL}/users/login
#        ...  method=POST
#        ...  requestHeaders=${headers}
#        ...  requestBody=${body}
#        ...  expectedStatusCode=200
#
#Logout
#    Make_HTTP_Request   logout request   ${BASEURL}/users/logout
#        ...   authType=JWT Token Setter
#        ...   expectedStatusCode=200
#
#Initialize Suite
#    INITIALIZE SECRETS
#    Login
#    Logout
##==================================================
#
*** Settings ***
Documentation    A resource file with reusable keywords and variables
Library          RESTLibrary
Library          Collections
Library          ../resources/ContactlistDoppler.py
Resource         ./api_keywords.robot

*** Variables ***
${BASEURL}    https://thinking-tester-contact-list.herokuapp.com
${EMAIL}      None
${PASSWORD}   None

*** Keywords ***
JWT Token Setter
    [Arguments]  ${request info}
    ${auth_token}=    Execute RC    <<<rc, login request, body, $.token>>>
    Set To Dictionary   ${request info.requestHeaders}      Authorization=${auth_token}
    RETURN  ${request info}

Login To API
    &{headers}=    Create Dictionary     Content-Type=application/json
    &{body}=       Create Dictionary     email=${EMAIL}     password=${PASSWORD}
    Make_HTTP_Request   login request   ${BASEURL}/users/login
        ...  method=POST
        ...  requestHeaders=${headers}
        ...  requestBody=${body}
        ...  expectedStatusCode=200

Logout From API
    Make_HTTP_Request   logout request   ${BASEURL}/users/logout
        ...   authType=JWT Token Setter
        ...   expectedStatusCode=200

Initialize API Session
    INITIALIZE SECRETS
    Login To API

Teardown API Session
    Logout From API
