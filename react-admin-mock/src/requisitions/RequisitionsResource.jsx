import { List, Datagrid, TextField, ChipField, NumberField, DateField, Show, SimpleShowLayout, Edit, SimpleForm, TextInput, NumberInput, SelectInput, DateInput, Create } from 'react-admin'

const statusChoices = [
  { id: 'Open', name: 'Open' },
  { id: 'In Review', name: 'In Review' },
  { id: 'Filled', name: 'Filled' },
]

export const RequisitionsList = (props) => (
  <List {...props} perPage={25} sort={{ field: 'requestedOn', order: 'DESC' }}>
    <Datagrid rowClick="show">
      <TextField source="id" />
      <TextField source="jobTitle" />
      <ChipField source="status" />
      <TextField source="city" />
      <TextField source="state" />
      <NumberField source="positions" />
      <DateField source="requestedOn" />
      <DateField source="neededBy" />
    </Datagrid>
  </List>
)

export const RequisitionsShow = (props) => (
  <Show {...props}>
    <SimpleShowLayout>
      <TextField source="id" />
      <TextField source="employerId" />
      <TextField source="jobTitle" />
      <TextField source="status" />
      <TextField source="city" />
      <TextField source="state" />
      <NumberField source="positions" />
      <DateField source="requestedOn" />
      <DateField source="neededBy" />
    </SimpleShowLayout>
  </Show>
)

export const RequisitionsEdit = (props) => (
  <Edit {...props}>
    <SimpleForm>
      <TextInput source="employerId" />
      <TextInput source="jobTitle" />
      <SelectInput source="status" choices={statusChoices} />
      <TextInput source="city" />
      <TextInput source="state" />
      <NumberInput source="positions" />
      <DateInput source="requestedOn" />
      <DateInput source="neededBy" />
    </SimpleForm>
  </Edit>
)

export const RequisitionsCreate = (props) => (
  <Create {...props}>
    <SimpleForm>
      <TextInput source="employerId" />
      <TextInput source="jobTitle" />
      <SelectInput source="status" choices={statusChoices} defaultValue="Open" />
      <TextInput source="city" />
      <TextInput source="state" />
      <NumberInput source="positions" />
      <DateInput source="requestedOn" />
      <DateInput source="neededBy" />
    </SimpleForm>
  </Create>
)


