import { List, Datagrid, TextField, ChipField, Show, SimpleShowLayout, Edit, SimpleForm, TextInput, SelectInput, Create } from 'react-admin'

export const EmployersList = (props) => (
  <List {...props} perPage={25} sort={{ field: 'name', order: 'ASC' }}>
    <Datagrid rowClick="show">
      <TextField source="id" />
      <TextField source="name" />
      <ChipField source="status" />
      <TextField source="ein" label="EIN" />
      <TextField source="phone" />
      <TextField source="email" />
      <TextField source="city" />
      <TextField source="state" />
    </Datagrid>
  </List>
)

export const EmployersShow = (props) => (
  <Show {...props}>
    <SimpleShowLayout>
      <TextField source="id" />
      <TextField source="name" />
      <TextField source="status" />
      <TextField source="ein" label="EIN" />
      <TextField source="phone" />
      <TextField source="email" />
      <TextField source="city" />
      <TextField source="state" />
    </SimpleShowLayout>
  </Show>
)

const statusChoices = [
  { id: 'Active', name: 'Active' },
  { id: 'Inactive', name: 'Inactive' },
]

export const EmployersEdit = (props) => (
  <Edit {...props}>
    <SimpleForm>
      <TextInput source="name" />
      <SelectInput source="status" choices={statusChoices} />
      <TextInput source="ein" label="EIN" />
      <TextInput source="phone" />
      <TextInput source="email" />
      <TextInput source="city" />
      <TextInput source="state" />
    </SimpleForm>
  </Edit>
)

export const EmployersCreate = (props) => (
  <Create {...props}>
    <SimpleForm>
      <TextInput source="name" />
      <SelectInput source="status" choices={statusChoices} defaultValue="Active" />
      <TextInput source="ein" label="EIN" />
      <TextInput source="phone" />
      <TextInput source="email" />
      <TextInput source="city" />
      <TextInput source="state" />
    </SimpleForm>
  </Create>
)


