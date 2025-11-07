*** Settings ***
Library      RESTLibrary
Resource     ./resource.robot
Library      ../resources/ContactListUI.py
Library      OperatingSystem

*** Variables ***
${TARGET_EMAIL}     asmith@samplemail.com
${NEW_ADDRESS}      MG Road Extension
${DOB_ERROR}        Contact validation failed: birthdate: Birthdate is invalid

*** Keywords ***
Add Multiple Contacts From JSON File
    [Arguments]    ${filename}
    ${path}=    Set Variable    ${EXECDIR}/resources/${filename}
    ${contact_list}=    Evaluate    json.load(open(r'''${path}'''))    json
    ${created_contacts}=    Create List

    FOR    ${contact}    IN    @{contact_list}
        ${payload}=    Evaluate    json.dumps(${contact})    json
        &{headers}=    Create Dictionary    Content-Type=application/json

        Make HTTP Request    add contact    ${BASEURL}/contacts
        ...    method=POST
        ...    authType=JWT Token Setter
        ...    requestHeaders=${headers}
        ...    requestBody=${payload}
        ...    expectedStatusCode=201
        ...    responseDataType=json

        ${contact_id}=    Execute RC    <<<rc, add contact, body, $._id>>>
        &{record}=        Create Dictionary    id=${contact_id}    email=${contact['email']}
        Append To List    ${created_contacts}    ${record}
        #Log To Console    Created contact: ${contact['email']} with ID: ${contact_id}
        #Log To Console    Contact added successfully
    END
    Set Suite Variable    ${CREATED_CONTACTS}    ${created_contacts}


Validate Contact In API
    [Arguments]    ${email}    ${expected_first}    ${expected_last}    ${expected_country}
    Make HTTP Request    get contacts    ${BASEURL}/contacts
    ...    method=GET
    ...    authType=JWT Token Setter
    ...    expectedStatusCode=200
    ...    responseDataType=json

    ${response_text}=    Execute RC    <<<rc, get contacts, body>>>
    ${response}=    Evaluate    json.loads("""${response_text}""")    json

    ${matched_contact}=    Set Variable    None
    FOR    ${contact}    IN    @{response}
        ${email_lower}=    Evaluate    "${contact['email']}.lower()"    modules=builtins
        ${target_lower}=   Evaluate    "${email}.lower()"    modules=builtins
        Run Keyword If    '${email_lower}' == '${target_lower}'    Set Test Variable    ${matched_contact}    ${contact}
    END

    Run Keyword If    "${matched_contact}" == "None"    Fail    Contact not found for email: ${email}
    Should Be Equal As Strings    ${expected_first}    ${matched_contact['firstName']}
    Should Be Equal As Strings    ${expected_last}     ${matched_contact['lastName']}
    Should Be Equal As Strings    ${email}             ${matched_contact['email']}
    Should Be Equal As Strings    ${expected_country}  ${matched_contact['country']}

Update Contact Address By Email
    [Arguments]    ${new_address}
    Make HTTP Request    get contacts    ${BASEURL}/contacts
    ...    method=GET
    ...    authType=JWT Token Setter
    ...    expectedStatusCode=200
    ...    responseDataType=json

    ${response_text}=    Execute RC    <<<rc, get contacts, body>>>
    ${contacts}=         Evaluate    json.loads("""${response_text}""")    json

    ${CONTACT_ID}=    Set Variable    None
    FOR    ${contact}    IN    @{contacts}
        ${email_lower}=   Evaluate    "${contact['email']}.lower()"    modules=builtins
        ${target_lower}=  Evaluate    "${TARGET_EMAIL}.lower()"    modules=builtins
        Run Keyword If    '${email_lower}' == '${target_lower}'    Set Test Variable    ${CONTACT_ID}    ${contact['_id']}
    END
    Run Keyword If    "${CONTACT_ID}" == "None"    Fail    Contact not found for email: ${TARGET_EMAIL}

    &{headers}=    Create Dictionary    Content-Type=application/json
    &{body}=       Create Dictionary    street1=${new_address}
    ${payload}=    Evaluate    json.dumps(${body})    json

    Make HTTP Request    update contact    ${BASEURL}/contacts/${CONTACT_ID}
    ...    method=PATCH
    ...    authType=JWT Token Setter
    ...    requestHeaders=${headers}
    ...    requestBody=${payload}
    ...    expectedStatusCode=200
    ...    responseDataType=json

    Log   Contact updated successfully
    Sleep    2s

Validate Contact Deleted By Email
    [Arguments]    ${target_email}
    Make HTTP Request    get contacts    ${BASEURL}/contacts
    ...    method=GET
    ...    authType=JWT Token Setter
    ...    expectedStatusCode=200
    ...    responseDataType=json

    ${response_text}=    Execute RC    <<<rc, get contacts, body>>>
    ${contacts}=         Evaluate    json.loads("""${response_text}""")    json

    ${CONTACT_FOUND}=    Set Variable    False
    FOR    ${contact}    IN    @{contacts}
        ${email_lower}=    Evaluate    "${contact['email']}.lower()"    modules=builtins
        ${target_lower}=   Evaluate    "${target_email}.lower()"    modules=builtins
        Run Keyword If    '${email_lower}' == '${target_lower}'    Set Test Variable    ${CONTACT_FOUND}    True
    END
    Run Keyword If    '${CONTACT_FOUND}' == 'True'    Fail    Contact still exists: ${target_email}
    Log   Contact successfully deleted from backend


Delete Duplicate Contacts By Email
    Make HTTP Request    get contacts    ${BASEURL}/contacts
    ...    method=GET
    ...    authType=JWT Token Setter
    ...    expectedStatusCode=200
    ...    responseDataType=json

    ${response_text}=    Execute RC    <<<rc, get contacts, body>>>
    ${contacts}=         Evaluate    json.loads("""${response_text}""")    json

    ${seen_emails}=      Create Dictionary
    ${duplicate_ids}=    Create List
    ${unique_emails}=    Create List

    FOR    ${contact}    IN    @{contacts}
        ${email}=         Set Variable    ${contact['email'].lower()}
        ${contact_id}=    Set Variable    ${contact['_id']}
        ${is_duplicate}=  Run Keyword And Return Status    Dictionary Should Contain Key    ${seen_emails}    ${email}
        Run Keyword If    ${is_duplicate}    Append To List    ${duplicate_ids}    ${contact_id}
        Run Keyword If    not ${is_duplicate}    Set To Dictionary    ${seen_emails}    ${email}    ${contact_id}
        Run Keyword If    not ${is_duplicate}    Append To List    ${unique_emails}    ${email}
    END

    FOR    ${id}    IN    @{duplicate_ids}
        Make HTTP Request    delete contact    ${BASEURL}/contacts/${id}
        ...    method=DELETE
        ...    authType=JWT Token Setter
        ...    expectedStatusCode=200
    END

    ${count}=    Get Length    ${duplicate_ids}
    log to console    Deleted ${count} duplicate contacts

    Set Test Variable    @{UNIQUE_EMAILS}    ${unique_emails}

Get Contact Count From API
    Make HTTP Request    get contacts    ${BASEURL}/contacts
    ...    method=GET
    ...    authType=JWT Token Setter
    ...    expectedStatusCode=200
    ...    responseDataType=json

    ${response_text}=    Execute RC    <<<rc, get contacts, body>>>
    ${contacts}=         Evaluate    json.loads("""${response_text}""")    json
    ${count}=            Get Length    ${contacts}
    RETURN    ${count}

