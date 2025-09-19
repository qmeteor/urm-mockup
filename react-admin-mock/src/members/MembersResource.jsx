import { List, Datagrid, TextField, ChipField, Show, SimpleShowLayout, Edit, SimpleForm, TextInput, SelectInput, Create } from 'react-admin'

export const MembersList = (props) => (
  <List {...props} perPage={25} sort={{ field: 'lastName', order: 'ASC' }}>
    <Datagrid rowClick="show">
      <TextField source="id" />
      <TextField source="firstName" label="First name" />
      <TextField source="lastName" label="Last name" />
      <ChipField source="status" />
      <TextField source="local" />
      <TextField source="classification" />
      <TextField source="phone" />
      <TextField source="email" />
    </Datagrid>
  </List>
)

export const MembersShow = (props) => (
  <Show {...props}>
    <SimpleShowLayout>
      <TextField source="id" />
      <TextField source="firstName" />
      <TextField source="lastName" />
      <TextField source="status" />
      <TextField source="local" />
      <TextField source="classification" />
      <TextField source="phone" />
      <TextField source="email" />
    </SimpleShowLayout>
  </Show>
)

const statusChoices = [
  { id: 'Active', name: 'Active' },
  { id: 'Inactive', name: 'Inactive' },
  { id: 'Suspended', name: 'Suspended' },
]

const classificationChoices = [
  { id: 'Apprentice', name: 'Apprentice' },
  { id: 'Journeyman', name: 'Journeyman' },
  { id: 'Foreman', name: 'Foreman' },
]

export const MembersEdit = (props) => (
  <Edit {...props}>
    <SimpleForm>
      <TextInput source="firstName" />
      <TextInput source="lastName" />
      <SelectInput source="status" choices={statusChoices} />
      <TextInput source="local" />
      <SelectInput source="classification" choices={classificationChoices} />
      <TextInput source="phone" />
      <TextInput source="email" />
    </SimpleForm>
  </Edit>
)

export const MembersCreate = (props) => (
  <Create {...props}>
    <SimpleForm>
      <TextInput source="firstName" />
      <TextInput source="lastName" />
      <SelectInput source="status" choices={statusChoices} defaultValue="Active" />
      <TextInput source="local" />
      <SelectInput source="classification" choices={classificationChoices} />
      <TextInput source="phone" />
      <TextInput source="email" />
    </SimpleForm>
  </Create>
)


