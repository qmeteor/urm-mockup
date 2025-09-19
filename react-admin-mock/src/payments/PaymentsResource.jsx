import { List, Datagrid, TextField, NumberField, DateField, ChipField, Show, SimpleShowLayout, Edit, SimpleForm, NumberInput, TextInput, SelectInput, DateInput, Create } from 'react-admin'

const statusChoices = [
  { id: 'Posted', name: 'Posted' },
  { id: 'Pending', name: 'Pending' },
  { id: 'Refunded', name: 'Refunded' },
]

const methodChoices = [
  { id: 'Card', name: 'Card' },
  { id: 'ACH', name: 'ACH' },
  { id: 'Cash', name: 'Cash' },
]

export const PaymentsList = (props) => (
  <List {...props} perPage={25} sort={{ field: 'date', order: 'DESC' }}>
    <Datagrid rowClick="show">
      <TextField source="id" />
      <TextField source="memberId" />
      <NumberField source="amount" options={{ style: 'currency', currency: 'USD' }} />
      <ChipField source="status" />
      <DateField source="date" />
      <TextField source="method" />
    </Datagrid>
  </List>
)

export const PaymentsShow = (props) => (
  <Show {...props}>
    <SimpleShowLayout>
      <TextField source="id" />
      <TextField source="memberId" />
      <NumberField source="amount" />
      <TextField source="status" />
      <DateField source="date" />
      <TextField source="method" />
    </SimpleShowLayout>
  </Show>
)

export const PaymentsEdit = (props) => (
  <Edit {...props}>
    <SimpleForm>
      <TextInput source="memberId" />
      <NumberInput source="amount" />
      <SelectInput source="status" choices={statusChoices} />
      <DateInput source="date" />
      <SelectInput source="method" choices={methodChoices} />
    </SimpleForm>
  </Edit>
)

export const PaymentsCreate = (props) => (
  <Create {...props}>
    <SimpleForm>
      <TextInput source="memberId" />
      <NumberInput source="amount" />
      <SelectInput source="status" choices={statusChoices} defaultValue="Posted" />
      <DateInput source="date" />
      <SelectInput source="method" choices={methodChoices} />
    </SimpleForm>
  </Create>
)


