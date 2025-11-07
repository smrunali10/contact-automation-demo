*** Settings ***
Library      RESTLibrary
Resource     ./resource.robot
Library      ../resources/ContactListUI.py
Library      OperatingSystem
Resource     ./api_keywords.robot
Library     ../resources/ContactlistDoppler.py
Library     ../resources/ContactDataGenerator.py


#Suite Setup      Initialize Suite
Suite Setup     Initialize API Session
Suite Teardown  Teardown API Session


*** Test Cases ***
Create Multiple Contacts Via API And Validate In UI
    [Tags]    API   UI
    Add Multiple Contacts From JSON File    contact.json
    Delete Duplicate Contacts By Email

    Open Browser And Login    ${EMAIL}    ${PASSWORD}
    ${emails}=    Create List
    FOR    ${contact}    IN    @{CREATED_CONTACTS}
        Append To List    ${emails}    ${contact['email']}
    END
    Validate Multiple Contacts In UI    ${emails}
    End Browser Session


Create Multiple Dynamic Contacts Via UI And Validate Via API
    [Tags]    UI    API    Dynamic
    Open Browser And Login    ${EMAIL}    ${PASSWORD}

    ${contacts}=    Generate Multiple Realistic Contacts   2
    Delete Duplicate Contacts By Email

    ${created_emails}=    Create List
    FOR    ${contact}    IN    @{contacts}
        ${email}=    Add Contact With Data
        ...    ${contact['first']}
        ...    ${contact['last']}
        ...    ${contact['birthdate']}
        ...    ${contact['email']}
        ...    ${contact['phone']}
        ...    ${contact['street1']}
        ...    ${contact['street2']}
        ...    ${contact['city']}
        ...    ${contact['state']}
        ...    ${contact['postal']}
        ...    ${contact['country']}
        Append To List    ${created_emails}    ${email}
    END

    End Browser Session
    Sleep    2s

    FOR    ${contact}    IN    @{contacts}
        Validate Contact In API
        ...    ${contact['email']}
        ...    ${contact['first']}
        ...    ${contact['last']}
        ...    ${contact['country']}
    END

Update Contact Via API And Validate In UI
    [Tags]    API    UI
    Update Contact Address By Email    ${NEW_ADDRESS}
    Sleep    2s

    Open Browser And Login    ${EMAIL}    ${PASSWORD}
    Validate Contact Address In UI    ${TARGET_EMAIL}    ${NEW_ADDRESS}
    End Browser Session

Delete Contact Via UI And Validate In API
    [Tags]    UI    API
    Open Browser And Login    ${EMAIL}    ${PASSWORD}
    Delete Contact By Email    ${TARGET_EMAIL}
    End Browser Session
    Sleep    2s

    Validate Contact Deleted By Email    ${TARGET_EMAIL}

Compare Contact Count Between UI And API
    Open Browser And Login    ${EMAIL}    ${PASSWORD}

    ${ui_count}=    Get Contact Count From UI
    ${api_count}=   Get Contact Count From API

    Run Keyword If    ${ui_count} == ${api_count}
    ...    Log To Console    Contact count matches: UI = ${ui_count}, API = ${api_count}

    Run Keyword If    ${ui_count} != ${api_count}
    ...    Log To Console    Contact count mismatch: UI = ${ui_count}, API = ${api_count}

    End Browser Session

#-------------Negative Test Case---------------------------------------------------------#
Add Contact Via UI With Invalid DOB
    [Tags]    UI    Negative
    Open Browser And Login    ${EMAIL}    ${PASSWORD}
    Fill Contact Form With Invalid DOB
    Validate DOB Error Message    ${DOB_ERROR}
    End Browser Session
#==================================================================================

