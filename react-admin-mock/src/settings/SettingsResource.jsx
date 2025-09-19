import { List, Datagrid, TextField, Show, SimpleShowLayout, Edit, SimpleForm, TextInput } from 'react-admin'

export const SettingsList = (props) => (
  <List {...props} perPage={50}>
    <Datagrid rowClick="edit">
      <TextField source="id" />
      <TextField source="key" />
      <TextField source="value" />
    </Datagrid>
  </List>
)

export const SettingsShow = (props) => (
  <Show {...props}>
    <SimpleShowLayout>
      <TextField source="id" />
      <TextField source="key" />
      <TextField source="value" />
    </SimpleShowLayout>
  </Show>
)

export const SettingsEdit = (props) => (
  <Edit {...props}>
    <SimpleForm>
      <TextInput source="key" />
      <TextInput source="value" />
    </SimpleForm>
  </Edit>
)


