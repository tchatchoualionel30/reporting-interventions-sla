from pbip import powerbi
from interventions import generate, analyse, export
from io_local import render, verify

if __name__ == '__main__':
    generate()
    model=analyse()
    export(model)
    render(model,dict(name='Vigie',title='Bilan des interventions',domain='Pilotage des contrats',
        accent='#07695e',base='#103838',pale='#def5ed',
        note='90 jours simulés · Délais calendaires · Données fictives',
        logo='<rect x="1" y="1" width="30" height="30" rx="8" fill="#82e2c6"/><path fill="none" stroke="#103838" stroke-width="3" d="M7 17l6 6L25 9"/>'))
    powerbi(model)
    verify()

