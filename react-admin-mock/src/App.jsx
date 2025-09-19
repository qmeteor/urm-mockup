import { Admin, Resource, Layout, AppBar, TitlePortal } from 'react-admin'
import fakeRestDataProvider from 'ra-data-fakerest'
import { members } from './data/members.js'
import { MembersList, MembersEdit, MembersCreate, MembersShow } from './members/MembersResource.jsx'
import { employers } from './data/employers.js'
import { EmployersList, EmployersEdit, EmployersCreate, EmployersShow } from './employers/EmployersResource.jsx'
import { requisitions } from './data/requisitions.js'
import { RequisitionsList, RequisitionsEdit, RequisitionsCreate, RequisitionsShow } from './requisitions/RequisitionsResource.jsx'
import { payments } from './data/payments.js'
import { PaymentsList, PaymentsEdit, PaymentsCreate, PaymentsShow } from './payments/PaymentsResource.jsx'
import { reports } from './data/reports.js'
import { ReportsList, ReportsShow } from './reports/ReportsResource.jsx'
import { settings } from './data/settings.js'
import { SettingsList, SettingsEdit, SettingsShow } from './settings/SettingsResource.jsx'

const dataProvider = fakeRestDataProvider({
  members,
  employers,
  requisitions,
  payments,
  reports,
  settings
}, true)

const MyAppBar = () => (
  <AppBar>
    <TitlePortal />
  </AppBar>
)

const MyLayout = (props) => <Layout {...props} appBar={MyAppBar} />

export default function App() {
  return (
    <Admin dataProvider={dataProvider} layout={MyLayout} title="Union Portal — Mock Admin">
      <Resource name="members" options={{ label: 'Members' }} list={MembersList} edit={MembersEdit} create={MembersCreate} show={MembersShow} />
      <Resource name="employers" options={{ label: 'Employers' }} list={EmployersList} edit={EmployersEdit} create={EmployersCreate} show={EmployersShow} />
      <Resource name="requisitions" options={{ label: 'Requisitions' }} list={RequisitionsList} edit={RequisitionsEdit} create={RequisitionsCreate} show={RequisitionsShow} />
      <Resource name="payments" options={{ label: 'Payments' }} list={PaymentsList} edit={PaymentsEdit} create={PaymentsCreate} show={PaymentsShow} />
      <Resource name="reports" options={{ label: 'Reports' }} list={ReportsList} show={ReportsShow} />
      <Resource name="settings" options={{ label: 'Settings' }} list={SettingsList} edit={SettingsEdit} show={SettingsShow} />
    </Admin>
  )
}
