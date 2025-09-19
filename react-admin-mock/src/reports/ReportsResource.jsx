import { List, Datagrid, TextField, DateField, Show, SimpleShowLayout } from 'react-admin'

export const ReportsList = (props) => (
  <List {...props} perPage={25} sort={{ field: 'updatedAt', order: 'DESC' }}>
    <Datagrid rowClick="show">
      <TextField source="id" />
      <TextField source="name" />
      <TextField source="type" />
      <TextField source="owner" />
      <DateField source="updatedAt" />
    </Datagrid>
  </List>
)

export const ReportsShow = (props) => (
  <Show {...props}>
    <SimpleShowLayout>
      <TextField source="id" />
      <TextField source="name" />
      <TextField source="type" />
      <TextField source="owner" />
      <DateField source="updatedAt" />
    </SimpleShowLayout>
  </Show>
)


